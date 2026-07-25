import json, os
from telethon import events
import config, utils
from utils import sbold

BINS_FILE = "Data/bins.json"

def load_bins():
    try:
        with open(BINS_FILE) as f:
            return json.load(f)
    except:
        return []

def register(client):
    @client.on(events.NewMessage(pattern=r'^/binlist(\s|$|@)'))
    async def binlist_command(event):
        if not utils.is_authorized(event):
            return
        uid = event.sender_id
        if not utils.is_admin(uid):
            await event.reply("You dont have permission to use this command!!")
            return
        bins = load_bins()
        if not bins:
            await event.reply("No BINs configured in Data/bins.json")
            return
        groups = {}
        for b in bins:
            label = b.get("label", "Bins")
            groups.setdefault(label, []).append(b)
        parts = []
        for label, items in groups.items():
            parts.append(f"{sbold(label)}")
            for item in items:
                num = item["id"]
                parts.append(f"{sbold(f'{num}.')} {item['bin']}")
            parts.append("")
        await event.reply("\n".join(parts), parse_mode='html')
