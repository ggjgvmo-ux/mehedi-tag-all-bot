#!/usr/bin/env python3
"""MEHEDI VAI - Tag All Bot
Group e /all likhle sob member ke mention kore dakbe.
Bot API member list dite pare na, tai bot jader message dekhbe tader mone rakhe.
Admin der /all chalate hobe. BotFather /setprivacy -> Disable lagbe.
"""
import json, os, time, urllib.request
from collections import defaultdict

TOKEN = os.environ.get("BOT_TOKEN", "").strip()
members = defaultdict(dict)  # chat_id -> {user_id: name}
admin_cache = {}

def api(method, **params):
    data = json.dumps(params).encode()
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{TOKEN}/{method}",
        data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=35) as r:
            return json.loads(r.read())
    except Exception:
        return {"ok": False}

def is_admin(chat_id, user_id):
    key = (chat_id, user_id)
    if key in admin_cache and time.time() - admin_cache[key][1] < 300:
        return admin_cache[key][0]
    res = api("getChatMember", chat_id=chat_id, user_id=user_id)
    status = res.get("result", {}).get("status", "") if res.get("ok") else ""
    ok = status in ("creator", "administrator")
    admin_cache[key] = (ok, time.time())
    return ok

def handle(msg):
    chat, user = msg.get("chat", {}), msg.get("from", {})
    text = msg.get("text") or ""
    if chat.get("type") not in ("group", "supergroup"):
        if text.startswith("/start"):
            api("sendMessage", chat_id=chat["id"],
                text="📢 MEHEDI VAI Tag All Bot\nAmake group e add koro, admin /all likhle sobaike dakbo.")
        return
    if user.get("is_bot"):
        return
    members[chat["id"]][user["id"]] = user.get("first_name", "Bondhu")
    if text.startswith("/ping"):
        api("sendMessage", chat_id=chat["id"], text="🏓 Tag all bot live ache!")
        return
    if text.startswith("/all"):
        if not is_admin(chat["id"], user["id"]):
            api("sendMessage", chat_id=chat["id"], text="⚠️ Shudhu admin /all chalate parbe.")
            return
        note = text[4:].strip() or "📢 Sobai aso! Live shuru hocche!"
        people = [(uid, name) for uid, name in members[chat["id"]].items() if uid != user["id"]]
        if not people:
            api("sendMessage", chat_id=chat["id"],
                text="Ekhono kauke chini na. Member ra group e message dile ami mone rakhbo.")
            return
        for i in range(0, len(people), 5):
            chunk = people[i:i+5]
            mentions = " ".join(
                f'<a href="tg://user?id={uid}">{name}</a>' for uid, name in chunk)
            api("sendMessage", chat_id=chat["id"],
                text=f"{note}\n{mentions}", parse_mode="HTML")
            time.sleep(1)

def main():
    if not TOKEN:
        print("BOT_TOKEN set koro age.")
        return
    print("Tag all bot chalu holo...")
    offset = 0
    while True:
        res = api("getUpdates", offset=offset, timeout=30, allowed_updates=["message"])
        if not res.get("ok"):
            time.sleep(3); continue
        for upd in res.get("result", []):
            offset = upd["update_id"] + 1
            if "message" in upd:
                try: handle(upd["message"])
                except Exception as e: print("Error:", e)

if __name__ == "__main__":
    main()
