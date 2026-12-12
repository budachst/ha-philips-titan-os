"""Titan OS compatible JointSPACE API.

Titan OS returns a malformed JSON body for activities/tv (an empty key in
channelList). haphilipsjs aborts the whole update on that. This subclass
reads the current channel from the raw response instead, so the update
continues and the active channel is known.
"""
import logging
import re

from haphilipsjs import NoneJsonData, PhilipsTV as _BasePhilipsTV

LOG = logging.getLogger(__name__)

_CHANNEL_RE = re.compile(
    r'"channel"\s*:\s*\{\s*"ccid"\s*:\s*(\d+)\s*,\s*"preset"\s*:\s*(\d+)\s*,'
    r'\s*"name"\s*:\s*"([^"]*)"'
)


def _parse_raw_channel(text: str):
    match = _CHANNEL_RE.search(text)
    if not match:
        return None
    ccid, preset, name = match.groups()
    return {
        "channel": {"ccid": int(ccid), "preset": int(preset), "name": name},
        "channelList": {},
    }


class PhilipsTV(_BasePhilipsTV):
    async def getChannelId(self):
        try:
            r = await self.getReq("activities/tv")
        except NoneJsonData as err:
            r = _parse_raw_channel(str(err))
        self.channel = r
        return r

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
