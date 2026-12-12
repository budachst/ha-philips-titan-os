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


class PhilipsTV(_BasePhilipsTV):
    """JointSPACE API with Titan OS workarounds."""

    # Channel list (or favourite list) id used for channel changes.
    preferred_list_id: str | None = None

    async def getChannelId(self):
        try:
            r = await self.getReq("activities/tv")
        except NoneJsonData as err:
            r = _parse_raw_channel(str(err), self.preferred_list_id)
        self.channel = r
        return r

    def preferred_channels(self) -> list[dict]:
        """Return the channels of the preferred list, with names."""
        list_id = self.preferred_list_id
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

    def _list_containing(self, ccid: str) -> str | None:
        """Return the id of a channel list that contains this ccid."""
        for list_id, channel_list in (self.channel_lists or {}).items():
            if any(str(ch.get("ccid")) == ccid for ch in channel_list.get("Channel", [])):
                return list_id
        return None

    def resolve_channel(self, media_id: str) -> tuple[str, str] | None:
        """Return (list_id, ccid) for a channel request.

        media_id is "<list>/<ccid>", a bare ccid, a preset number of the
        preferred list, or a channel name. A channel that also exists in the
        preferred list (same ccid or same name) is switched to via that list,
        so the TV keeps the preferred list active.
        """
        list_id, _, value = media_id.partition("/")
        if not value:
            list_id, value = "", list_id
        value = value.strip()

        preferred = self.preferred_channels()
        if preferred:
            target = self.preferred_list_id
            for ch in preferred:
                if str(ch["ccid"]) == value:
                    return target, value
            if not list_id:
                for ch in preferred:
                    if str(ch.get("preset")) == value:
                        return target, str(ch["ccid"])
            name = (self.channels or {}).get(value, {}).get("name") or value
            for ch in preferred:
                if _same_name(ch.get("name"), name):
                    return target, str(ch["ccid"])

        if list_id:
            LOG.info("Channel %s not in preferred list, using list %s", value, list_id)
            return list_id, value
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

    async def getChannelLists(self):
        """Read channel lists and log named channels once (diagnostic)."""
        r = await super().getChannelLists()
        named = []
        for list_id, channel_list in (self.channel_lists or {}).items():
            for ch in channel_list.get("Channel", []):
                if ch.get("name"):
                    named.append(
                        f"list={list_id} ccid={ch.get('ccid')} "
                        f"preset={ch.get('preset')} name={ch.get('name')}"
                    )
        LOG.warning(
            "Titan OS Kanalliste: %d benannte Kanaele\n%s", len(named), "\n".join(named)
        )
        return r
