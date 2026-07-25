import re, time, html
from telethon import events
import config, utils, database as db
from utils import sbold, premium_emoji, format_hit_log, send_hit_log
from Api.stripe import check_stripe

def register(client):
    @client.on(events.NewMessage(pattern=r'^/co(\s|$|@)'))
    async def co_command(event):
        if not utils.is_authorized(event):
            return
        uid = event.sender_id
        if not utils.is_admin(uid):
            await event.reply("𝗬𝗼𝘂 𝗱𝗼𝗻𝘁 𝗵𝗮𝘃𝗲 𝗽𝗲𝗿𝗺𝗶𝘀𝘀𝗶𝗼𝗻 𝘁𝗼 𝘂𝘀𝗲 𝘁𝗵𝗶𝘀 𝗰𝗼𝗺𝗺𝗮𝗻𝗱!!")
            return

        _, proxy_raw = utils.get_proxy_dict()
        if not proxy_raw:
            await event.reply("╰ 𝗣𝗹𝗲𝗮𝘀𝗲 𝗳𝗶𝗿𝘀𝘁 𝗮𝗱𝗱 𝘆𝗼𝘂𝗿 𝗽𝗿𝗼𝘅𝘆")
            return

        args = event.text.split()
        if len(args) < 2:
            await event.reply(
                "/co <url> <cc|mm|yyyy|cvv>\n\n"
                "Or reply to a message with cards."
            )
            return

        url = args[1]
        if not any(x in url for x in ["checkout.stripe.com", "buy.stripe.com", "cs_live"]):
            await event.reply((
                "𝗜𝗻𝘃𝗮𝗹𝗶𝗱 𝗨𝗥𝗟\n"
                "━━━━━━━━━━━━━━\n"
                "𝗧𝗵𝗲 𝗨𝗥𝗟 𝘆𝗼𝘂 𝗲𝗻𝘁𝗲𝗿𝗲𝗱 𝗶𝘀 𝗻𝗼𝘁 𝘀𝘂𝗽𝗽𝗼𝗿𝘁𝗲𝗱.\n"
                "𝗢𝗻𝗹𝘆 𝗦𝘁𝗿𝗶𝗽𝗲 𝗰𝗵𝗲𝗰𝗸𝗼𝘂𝘁 𝗹𝗶𝗻𝗸𝘀 𝗮𝗿𝗲 𝗮𝗹𝗹𝗼𝘄𝗲𝗱.\n"
                "━━━━━━━━━━━━━━\n"
                "𝗨𝗥𝗟 𝗺𝘂𝘀𝘁 𝗰𝗼𝗻𝘁𝗮𝗶𝗻:\n"
                "checkout.stripe.com\n"
                "buy.stripe.com\n"
                "cs_live\n"
                "━━━━━━━━━━━━━━"
            ))
            return

        raw_text = event.text[len(args[0]) + len(args[1]) + 2:]
        cards_raw = re.findall(r'\d{13,19}[|]\d{1,2}[|]\d{2,4}[|]\d{3,4}', raw_text)
        if not cards_raw and event.is_reply:
            replied = await event.get_reply_message()
            target = replied.text or replied.caption or ""
            cards_raw = re.findall(r'\d{13,19}[|]\d{1,2}[|]\d{2,4}[|]\d{3,4}', target)
        if not cards_raw:
            await event.reply("[!] 𝗡𝗼 𝘃𝗮𝗹𝗶𝗱 𝗰𝗮𝗿𝗱𝘀 𝗳𝗼𝘂𝗻𝗱!")
            return

        cards = []
        for c in cards_raw[:10]:
            p = re.split(r'[|:/\\\-\s]+', c)
            if len(p) >= 4:
                cards.append({"cc": p[0], "month": p[1].zfill(2), "year": ("20" + p[2])[-4:] if len(p[2]) <= 2 else p[2], "cvv": p[3], "full": c})

        status_msg = await event.reply(
            f"{sbold('RIP')}\n"
            f"━━━━━━━━━━━━━━\n"
            f"𝗙𝗲𝘁𝗰𝗵𝗶𝗻𝗴 𝗰𝗵𝗲𝗰𝗸𝗼𝘂𝘁 𝗱𝗲𝘁𝗮𝗶𝗹𝘀...\n"
            f"━━━━━━━━━━━━━━",
            parse_mode='html'
        )

        t0 = time.time()
        data = await check_stripe(url, cards[0]["full"], proxy_raw)
        utils.release_proxy(proxy_raw)
        t = time.time() - t0

        status = data.get("status", "ERROR")
        msg = data.get("message", "Unknown")
        merchant = data.get("merchant", "N/A")
        product = data.get("product", "N/A")
        amount = data.get("amount", "N/A")
        success_url = data.get("success_url", "N/A")
        card_shown = data.get("card", cards[0]["full"])

        has_charged = status == "CHARGED"

        status_labels = {"CHARGED": "𝐂𝐡𝐚𝐫𝐠𝐞𝐝", "LIVE": "𝐋𝐢𝐯𝐞", "3DS": "𝟑𝐃𝐒", "HCAPTCHA": "𝐇𝐜𝐚𝐩𝐭𝐜𝐡𝐚", "DECLINED": "𝐃𝐞𝐜𝐥𝐢𝐧𝐞𝐝", "ERROR": "𝐄𝐫𝐫𝐨𝐫"}
        status_label = status_labels.get(status, "𝐄𝐫𝐫𝐨𝐫")

        msg_raw = data.get("message", "")
        if " - " in msg_raw:
            code_part, desc_part = msg_raw.split(" - ", 1)
            formatted_msg = f"{code_part.lower()} - {desc_part.capitalize()}"
        elif ": " in msg_raw:
            code_part, desc_part = msg_raw.split(": ", 1)
            formatted_msg = f"{code_part.lower()}: {desc_part.capitalize()}"
        else:
            formatted_msg = msg_raw.capitalize()

        header = (
            f"{sbold('RIP')}\n"
            f"━━━━━━━━━━━━━━\n"
            f"𝗦𝗶𝘁𝗲: {html.escape(merchant)}\n"
        )
        if has_charged and success_url and success_url != "N/A":
            header += f"𝗦𝘂𝗰𝗰𝗲𝘀𝘀 𝗨𝗿𝗹: <a href='{success_url}'>Click Here</a>\n"
        header += (
            f"𝗔𝗺𝗼𝘂𝗻𝘁: {amount}\n"
            f"𝗖𝗮𝗿𝗱𝘀: {len(cards)}\n"
            f"━━━━━━━━━━━━━━\n"
        )

        card_results = (
            f"𝗖𝗮𝗿𝗱 #1:\n"
            f"<code>{html.escape(card_shown)}</code>\n"
            f"𝗦𝘁𝗮𝘁𝘂𝘀: {status_label}\n"
            f"𝗥𝗲𝘀𝗽𝗼𝗻𝘀𝗲: {html.escape(formatted_msg)}\n"
            f"𝗧𝗶𝗺𝗲: {t:.1f}s\n"
            f"━━━━━━━━━━━━━━\n"
        )

        footer = f"[✓] 𝗔𝗹𝗹 𝗰𝗮𝗿𝗱𝘀 𝗽𝗿𝗼𝗰𝗲𝘀𝘀𝗲𝗱 𝘀𝘂𝗰𝗰𝗲𝘀𝘀𝗳𝘂𝗹𝗹𝘆\n𝗥𝗲𝗾 𝗕𝘆: <a href=\"tg://user?id={uid}\">{html.escape(sbold(event.sender.first_name or ''))}</a>"

        await client.edit_message(event.chat_id, status_msg.id,
            header + card_results + footer, parse_mode='html', link_preview=False)

        if status in ("CHARGED", "LIVE"):
            tag = "💎" if status == "CHARGED" else "✅"
            label = "CHARGED" if status == "CHARGED" else "LIVE"
            log_text = format_hit_log(merchant, msg, amount,
                f"<a href=\"tg://user?id={uid}\">{html.escape(sbold(event.sender.first_name or ''))}</a> [𝗔𝗗𝗠𝗜𝗡]", tag, label)
            await send_hit_log(client, log_text)
            if status == "CHARGED":
                pass
