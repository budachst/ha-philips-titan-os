"""Titan OS compatible JointSPACE API.

Titan OS returns a malformed JSON body for activities/tv (an empty key in
channelList). haphilipsjs aborts the whole update on that. This subclass
reads the current channel from the raw response instead, so the update
continues and the active channel is known.

Titan OS also switches the TV's active channel list to whatever list a
channel change names. To keep the TV on the list the viewer uses (for
example the favourites list "favsat"), channel changes are resolved to a
channel in the preferred list where possible.
"""
import logging
import re

from haphilipsjs import NoneJsonData, PhilipsTV as _BasePhilipsTV

LOG = logging.getLogger(__name__)

_CHANNEL_RE = re.compile(
    r'"channel"\s*:\s*\{\s*"ccid"\s*:\s*(\d+)\s*,\s*"preset"\s*:\s*(\d+)\s*,'
    r'\s*"name"\s*:\s*"([^"]*)"'
)


def _parse_raw_channel(text: str, list_id: str | None):
    match = _CHANNEL_RE.search(text)
    if not match:
        return None
    ccid, preset, name = match.groups()
    # Titan OS does not report the active list id; assume the preferred one.
    return {
        "channel": {"ccid": int(ccid), "preset": int(preset), "name": name},
        "channelList": {"id": list_id} if list_id else {},
    }


def _same_name(a: str | None, b: str | None) -> bool:
    return bool(a and b) and a.strip().casefold() == b.strip().casefold()


def _ccid_prefix(channels: list[dict]) -> str | None:
    """Return the ccid prefix of a list, e.g. "3000" for ccid 300036 / preset 36."""
    for ch in channels:
        ccid, preset = str(ch.get("ccid", "")), str(ch.get("preset") or 0)
        if preset != "0" and ccid.endswith(preset) and len(ccid) > len(preset):
            return ccid[: -len(preset)]
    return None


class PhilipsTV(_BasePhilipsTV):
    """JointSPACE API with Titan OS workarounds."""

    # Default channel list (or favourite list) id for channel changes.
    preferred_list_id: str | None = None
    # List of the last channel change from HA. Titan OS does not report the
    # active list, so this is the best guess for it.
    last_list_id: str | None = None

    # Last raw activities/tv answer, for diagnostics.
    channel_raw: str | None = None
    # Channel set from HA. Titan OS reports a wrong channel after a channel
    # change via the API, so this one is shown until the TV's answer changes.
    _own_channel: dict | None = None
    _own_channel_raw: str | None = None
    # Last channel seen on the tuner, to switch back from HDMI.
    last_tv_ccid: str | None = None

    async def getChannelId(self):
        try:
            r = await self.getReq("activities/tv")
            raw = repr(r)
        except NoneJsonData as err:
            raw = str(err)
            r = _parse_raw_channel(raw, self.last_list_id or self.preferred_list_id)
        LOG.debug("activities/tv raw: %s", raw)
        self.channel_raw = raw
        r = self._correct_channel(r)

        if self._own_channel is not None:
            if self._own_channel_raw is None:
                # First answer after our channel change: remember it.
                self._own_channel_raw = raw
            if raw == self._own_channel_raw:
                r = self._own_channel
            else:
                LOG.debug("TV reports another channel, dropping own channel")
                self._own_channel = None
                self._own_channel_raw = None

        self.channel = r
        if ccid := ((r or {}).get("channel") or {}).get("ccid"):
            self.last_tv_ccid = str(ccid)
        return r

    async def setChannel(self, ccid, list_id=None):
        result = await super().setChannel(ccid, list_id)
        if result:
            self.last_list_id = list_id
            name = ((self.channels or {}).get(str(ccid)) or {}).get("name", "")
            self._own_channel = {
                "channel": {"ccid": int(ccid), "name": name},
                "channelList": {"id": list_id} if list_id else {},
            }
            self._own_channel_raw = None
            self.channel = self._own_channel
        return result

    def _correct_channel(self, r):
        """Fix the channel reported by Titan OS.

        Titan OS reports ccid = <list prefix> + <0-based position in the
        channel list> instead of <prefix> + <preset>, e.g. 30001 (Das Erste
        HD) while ZDF HD (ccid 30002, position 1) is tuned. Map the position
        back to the real channel.
        """
        if not r or (ccid := (r.get("channel") or {}).get("ccid")) is None:
            return r
        reported = str(ccid)
        for channel_list in (self.channel_lists or {}).values():
            channels = channel_list.get("Channel", [])
            prefix = _ccid_prefix(channels)
            if not prefix or not reported.startswith(prefix):
                continue
            rest = reported[len(prefix) :]
            if not rest.isdigit() or int(rest) >= len(channels):
                continue
            real = channels[int(rest)]
            if not real.get("name"):
                continue
            LOG.debug("Reported ccid %s is %s (%s)", ccid, real["ccid"], real["name"])
            return {
                **r,
                "channel": {
                    "ccid": real["ccid"],
                    "preset": real.get("preset"),
                    "name": real["name"],
                },
            }
        return r

    def list_ids(self) -> list[str]:
        """Return the ids of all channel lists and favourite lists."""
        return [*(self.channel_lists or {}), *(self.favorite_lists or {})]

    def list_channels(self, list_id: str | None) -> list[dict]:
        """Return the channels of a channel or favourite list, with names."""
        if not list_id:
            return []
        if favorites := (self.favorite_lists or {}).get(list_id):
            return [
                {
                    **(self.channels or {}).get(str(fav["ccid"]), {}),
                    "ccid": fav["ccid"],
                    "preset": fav.get("preset"),
                }
                for fav in favorites.get("channels", [])
            ]
        if channel_list := (self.channel_lists or {}).get(list_id):
            return [ch for ch in channel_list.get("Channel", []) if ch.get("name")]
        return []

    def _find(self, channels: list[dict], value: str, allow_preset: bool) -> str | None:
        """Return the ccid in channels matching a ccid, preset or name."""
        for ch in channels:
            if str(ch["ccid"]) == value:
                return value
        if allow_preset:
            for ch in channels:
                if str(ch.get("preset")) == value:
                    return str(ch["ccid"])
        name = (self.channels or {}).get(value, {}).get("name") or value
        for ch in channels:
            if _same_name(ch.get("name"), name):
                return str(ch["ccid"])
        return None

    def _list_containing(self, ccid: str) -> str | None:
        """Return the id of a channel list that contains this ccid."""
        for list_id, channel_list in (self.channel_lists or {}).items():
            if any(str(ch.get("ccid")) == ccid for ch in channel_list.get("Channel", [])):
                return list_id
        return None

    def resolve_channel(
        self, media_id: str, list_id: str | None = None
    ) -> tuple[str, str] | None:
        """Return (list_id, ccid) for a channel request.

        media_id is "<list>/<ccid>", a bare ccid, a preset number or a
        channel name. With list_id the channel must be in that list.
        Otherwise the preferred list is tried first (same ccid or same
        name), so the TV keeps it active, then any list containing it.
        """
        hint, _, value = media_id.partition("/")
        if not value:
            hint, value = "", hint
        value = value.strip()
        allow_preset = not hint

        if list_id:
            ccid = self._find(self.list_channels(list_id), value, allow_preset)
            return (list_id, ccid) if ccid else None

        if ccid := self._find(
            self.list_channels(self.preferred_list_id), value, allow_preset
        ):
            return self.preferred_list_id, ccid

        if hint:
            LOG.info("Channel %s not in preferred list, using list %s", value, hint)
            return hint, value
        if found := self._list_containing(value):
            LOG.info("Channel %s not in preferred list, using list %s", value, found)
            return found, value
        for ch in (self.channels or {}).values():
            if _same_name(ch.get("name"), value) and (
                found := self._list_containing(str(ch["ccid"]))
            ):
                LOG.info("Channel %s not in preferred list, using list %s", value, found)
                return found, str(ch["ccid"])
        return None

    # Titan OS has no source list (sources returns 403). The context only
    # tells whether the tuner or an external input (HDMI) is active, not which
    # HDMI port.
    SOURCE_TV = "TV"
    SOURCE_HDMI = "HDMI"

    @property
    def active_source(self) -> str | None:
        """Return SOURCE_TV, SOURCE_HDMI or None if unknown."""
        level1 = (self.context or {}).get("level1") or ""
        if level1 == "WatchExtension":
            return self.SOURCE_HDMI
        if level1.startswith("Watch"):
            return self.SOURCE_TV
        return None

    async def watch_tv(self) -> bool:
        """Switch back to the tuner.

        Titan OS rejects the WatchTV key. Fallback: tune the last channel
        seen on the tuner (or the first channel of the preferred list).
        """
        if await self.sendKey("WatchTV"):
            return True
        LOG.debug("WatchTV key rejected, tuning last channel instead")
        target = None
        if self.last_tv_ccid:
            target = self.resolve_channel(self.last_tv_ccid)
        if not target and (channels := self.list_channels(self.preferred_list_id)):
            target = (self.preferred_list_id, str(channels[0]["ccid"]))
        if not target:
            return False
        list_id, ccid = target
        return bool(await self.setChannel(ccid, list_id))

    # Read-only endpoints checked for diagnostics, to find out how Titan OS
    # handles input sources. GET only, nothing is changed on the TV.
    PROBE_PATHS = (
        "sources",
        "sources/current",
        "activities/current",
        "context",
        "applications",
        "input",
        "inputs",
        "menuitems/settings/structure",
    )

    async def probe(self, path: str, limit: int = 20000) -> dict:
        """GET a path and return status and body, without marking it dead."""
        try:
            resp = await self.session.get(self._url(path))
        except Exception as err:  # noqa: BLE001 - diagnostics only
            return {"error": f"{type(err).__name__}: {err}"}
        text = resp.text
        return {
            "status": resp.status_code,
            "content_type": resp.headers.get("content-type"),
            "body": text[:limit],
            "truncated": len(text) > limit,
        }
