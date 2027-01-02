# ©️ LISA-KOREA | @LISA_FAN_LK | NT_BOT_CHANNEL | TG-SORRY


import logging
import re
logging.basicConfig(level=logging.DEBUG,
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)
import requests, urllib.parse, filetype, os, sys, time, shutil, tldextract, asyncio, json, math
from PIL import Image
from plugins.config import Config
from plugins.script import Translation
logging.getLogger("pyrogram").setLevel(logging.WARNING)
from pyrogram import filters
import os
import time
import random
from pyrogram import enums
from pyrogram import Client
from plugins.functions.verify import verify_user, check_token, check_verification, get_token
from plugins.functions.forcesub import handle_force_subscribe
from plugins.functions.display_progress import humanbytes
from plugins.functions.help_uploadbot import DownLoadFile
from plugins.functions.display_progress import progress_for_pyrogram, humanbytes, TimeFormatter
from hachoir.metadata import extractMetadata
from hachoir.parser import createParser
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from pyrogram.errors import UserNotParticipant
from plugins.functions.ran_text import random_char
from plugins.database.database import db
from plugins.database.add import AddUser
from pyrogram.types import Thumbnail
cookies_file = 'cookies.txt'

def _cookies_args():
    """Only pass --cookies when cookies.txt is a real Netscape cookie file.
    An empty/missing file must not break every download."""
    try:
        if os.path.isfile(cookies_file) and os.path.getsize(cookies_file) > 0:
            with open(cookies_file, "r", encoding="utf-8", errors="ignore") as _f:
                _head = _f.read(200)
            if "Netscape HTTP Cookie File" in _head or "\t" in _head:
                return ["--cookies", cookies_file]
    except Exception:
        pass
    return []




@Client.on_message(filters.private & filters.regex(pattern=".*http.*"))
async def echo(bot, update):
    if update.from_user.id != Config.OWNER_ID:  
        if not await check_verification(bot, update.from_user.id) and Config.TRUE_OR_FALSE:
            button = [[
                InlineKeyboardButton("✓⃝ Vᴇʀɪꜰʏ ✓⃝", url=await get_token(bot, update.from_user.id, f"https://telegram.me/{Config.BOT_USERNAME}?start="))
                ],[
                InlineKeyboardButton("🔆 Wᴀᴛᴄʜ Hᴏᴡ Tᴏ Vᴇʀɪꜰʏ 🔆", url=f"{Config.VERIFICATION}")
            ]]
            await update.reply_text(
                text="<b>Pʟᴇᴀsᴇ Vᴇʀɪꜰʏ Fɪʀsᴛ Tᴏ Usᴇ Mᴇ</b>",
                protect_content=True,
                reply_markup=InlineKeyboardMarkup(button)
            )
            return
    if Config.LOG_CHANNEL:
        try:
            log_message = await update.forward(Config.LOG_CHANNEL)
            log_info = "Message Sender Information\n"
            log_info += "\nFirst Name: " + update.from_user.first_name
            log_info += "\nUser ID: " + str(update.from_user.id)
            log_info += "\nUsername: @" + (update.from_user.username if update.from_user.username else "")
            log_info += "\nUser Link: " + update.from_user.mention
            await log_message.reply_text(
                text=log_info,
                disable_web_page_preview=True,
                quote=True
            )
        except Exception as error:
            print(error)
    if not update.from_user:
        return await update.reply_text("I don't know about you sar :(")
    await AddUser(bot, update)
    if Config.UPDATES_CHANNEL:
        fsub = await handle_force_subscribe(bot, update)
        if fsub == 400:
            return


    logger.info(update.from_user)
    url = update.text
    youtube_dl_username = None
    youtube_dl_password = None
    file_name = None

    print(url)
    if "|" in url:
        url_parts = url.split("|")
        if len(url_parts) == 2:
            url = url_parts[0]
            file_name = url_parts[1]
        elif len(url_parts) == 4:
            url = url_parts[0]
            file_name = url_parts[1]
            youtube_dl_username = url_parts[2]
            youtube_dl_password = url_parts[3]
        else:
            for entity in update.entities:
                if entity.type == "text_link":
                    url = entity.url
                elif entity.type == "url":
                    o = entity.offset
                    l = entity.length
                    url = url[o:o + l]
        if url is not None:
            url = url.strip()
        if file_name is not None:
            file_name = file_name.strip()
        # https://stackoverflow.com/a/761825/4723940
        if youtube_dl_username is not None:
            youtube_dl_username = youtube_dl_username.strip()
        if youtube_dl_password is not None:
            youtube_dl_password = youtube_dl_password.strip()
        logger.info(url)
        logger.info(file_name)
    else:
        _m = re.match(r"^\s*(https?://\S+)\s+(.+?)\s*$", url, re.S)
        if _m and not _m.group(2).startswith("http"):
            url, file_name = _m.group(1), _m.group(2)
        else:
            for entity in update.entities:
                if entity.type == "text_link":
                    url = entity.url
                elif entity.type == "url":
                    o = entity.offset
                    l = entity.length
                    url = url[o:o + l]
    if Config.HTTP_PROXY != "":
        command_to_exec = [
            sys.executable, "-m", "yt_dlp",
            "--no-warnings",
            "--allow-dynamic-mpd",
            *_cookies_args(),
            "--no-check-certificate",
            "-j",
            url,
            "--proxy", Config.HTTP_PROXY
        ]
    else:
        command_to_exec = [
            sys.executable, "-m", "yt_dlp",
            "--no-warnings",
            "--allow-dynamic-mpd",
            *_cookies_args(),
            "--no-check-certificate",
            "-j",
            url,
            "--geo-bypass-country",
            "IN"

        ]
    if youtube_dl_username is not None:
        command_to_exec.append("--username")
        command_to_exec.append(youtube_dl_username)
    if youtube_dl_password is not None:
        command_to_exec.append("--password")
        command_to_exec.append(youtube_dl_password)
    logger.info(command_to_exec)
    chk = await bot.send_message(
            chat_id=update.chat.id,
            text=f'ᴘʀᴏᴄᴇssɪɴɢ ʏᴏᴜʀ ʟɪɴᴋ ⌛',
            disable_web_page_preview=True,
            reply_to_message_id=update.id,
            parse_mode=enums.ParseMode.HTML
          )
    process = await asyncio.create_subprocess_exec(
        *command_to_exec,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    # Wait for the subprocess to finish
    stdout, stderr = await process.communicate()
    e_response = stderr.decode().strip()
    logger.info(e_response)
    t_response = stdout.decode().strip()
    if e_response and "nonnumeric port" not in e_response:
        # logger.warn("Status : FAIL", exc.returncode, exc.output)
        error_message = e_response.replace("please report this issue on https://yt-dl.org/bug . Make sure you are using the latest version; see  https://yt-dl.org/update  on how to update. Be sure to call youtube-dl with the --verbose flag and include its complete output.", "")
        if "This video is only available for registered users." in error_message:
            error_message += Translation.SET_CUSTOM_USERNAME_PASSWORD
        await chk.delete()
        
        time.sleep(10)
        await bot.send_message(
            chat_id=update.chat.id,
            text=Translation.NO_VOID_FORMAT_FOUND.format(str(error_message)),
            reply_to_message_id=update.id,
            disable_web_page_preview=True
        )
        return False
    if t_response:
        x_reponse = t_response
        if "\n" in x_reponse:
            x_reponse, _ = x_reponse.split("\n")
        response_json = json.loads(x_reponse)
        randem = random_char(5)
        save_ytdl_json_path = Config.DOWNLOAD_LOCATION + \
            "/" + str(update.from_user.id) + f'{randem}' + ".json"
        with open(save_ytdl_json_path, "w", encoding="utf8") as outfile:
            json.dump(response_json, outfile, ensure_ascii=False)
        # logger.info(response_json)
        inline_keyboard = []
        duration = None
        if "duration" in response_json:
            duration = response_json["duration"]
        if "formats" in response_json:
            for formats in response_json["formats"]:
                format_id = formats.get("format_id")
                format_string = formats.get("format_note")
                if format_string is None:
                    format_string = formats.get("format")
                if "DASH" in format_string.upper():
                    continue
          
                format_ext = formats.get("ext")
                if formats.get('filesize'):
                    size = formats['filesize']
                elif formats.get('filesize_approx'):
                    size = formats['filesize_approx']
                else:
                    size = 0
                cb_string_video = "{}|{}|{}|{}".format(
                    "video", format_id, format_ext, randem)
                cb_string_file = "{}|{}|{}|{}".format(
                    "file", format_id, format_ext, randem)
                if format_string is not None and not "audio only" in format_string:
                    ikeyboard = [
                        InlineKeyboardButton(
                            "📁 " + format_string + " " + format_ext + " " + humanbytes(size) + " ",
                            callback_data=(cb_string_video).encode("UTF-8")
                        )
                    ]
                    """if duration is not None:
                        cb_string_video_message = "{}|{}|{}|{}|{}".format(
                            "vm", format_id, format_ext, ran, randem)
                        ikeyboard.append(
                            InlineKeyboardButton(
                                "VM",
                                callback_data=(
                                    cb_string_video_message).encode("UTF-8")
                            )
                        )"""
                else:
                    # special weird case :\
                    ikeyboard = [
                        InlineKeyboardButton(
                            "📁 [" +
                            "] ( " +
                            humanbytes(size) + " )",
                            callback_data=(cb_string_video).encode("UTF-8")
                        )
                    ]
                inline_keyboard.append(ikeyboard)
            if duration is not None:
                cb_string_64 = "{}|{}|{}|{}".format("audio", "64k", "mp3", randem)
                cb_string_128 = "{}|{}|{}|{}".format("audio", "128k", "mp3", randem)
                cb_string_320 = "{}|{}|{}|{}".format("audio", "320k", "mp3", randem)
                inline_keyboard.append([
                    InlineKeyboardButton(
                        "🎵 ᴍᴘ𝟹 " + "(" + "64 ᴋʙᴘs" + ")", callback_data=cb_string_64.encode("UTF-8")),
                    InlineKeyboardButton(
                        "🎵 ᴍᴘ𝟹 " + "(" + "128 ᴋʙᴘs" + ")", callback_data=cb_string_128.encode("UTF-8"))
                ])
                inline_keyboard.append([
                    InlineKeyboardButton(
                        "🎵 ᴍᴘ𝟹 " + "(" + "320 ᴋʙᴘs" + ")", callback_data=cb_string_320.encode("UTF-8"))
                ])
                inline_keyboard.append([                 
                    InlineKeyboardButton(
                        "🔒 ᴄʟᴏsᴇ", callback_data='close')               
                ])
        else:
            format_id = response_json["format_id"]
            format_ext = response_json["ext"]
            cb_string_file = "{}|{}|{}|{}".format(
                "file", format_id, format_ext, randem)
            cb_string_video = "{}|{}|{}|{}".format(
                "video", format_id, format_ext, randem)
            inline_keyboard.append([
                InlineKeyboardButton(
                    "📁 Document",
                    callback_data=(cb_string_video).encode("UTF-8")
                )
            ])
        reply_markup = InlineKeyboardMarkup(inline_keyboard)
        await chk.delete()
        await bot.send_message(
            chat_id=update.chat.id,
            text=Translation.FORMAT_SELECTION.format(Thumbnail) + "\n" + Translation.SET_CUSTOM_USERNAME_PASSWORD,
            reply_markup=reply_markup,
            disable_web_page_preview=True,
            reply_to_message_id=update.id
        )
    else:
        #fallback for nonnumeric port a.k.a seedbox.io
        inline_keyboard = []
        cb_string_file = "{}={}={}".format(
            "file", "LFO", "NONE")
        cb_string_video = "{}={}={}".format(
            "video", "OFL", "ENON")
        inline_keyboard.append([
            InlineKeyboardButton(
                "📁 ᴍᴇᴅɪᴀ",
                callback_data=(cb_string_video).encode("UTF-8")
            )
        ])
        reply_markup = InlineKeyboardMarkup(inline_keyboard)
        await chk.delete(True)
        await bot.send_message(
            chat_id=update.chat.id,
            text=Translation.FORMAT_SELECTION,
            reply_markup=reply_markup,
            disable_web_page_preview=True,
            reply_to_message_id=update.id
        )

# ---- New site support (site_dl merged) ----
# Site DL plugin: app.py-r sob site resolver, Pixeldrain chara direct Telegram upload
import os, re, uuid, threading, subprocess, sys, json, time, random, string, asyncio
from urllib.parse import urlparse, unquote, urljoin
import requests
from pyrogram import Client, filters, StopPropagation
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton

DOWNLOAD_DIR = os.environ.get("DOWNLOAD_DIR", "/tmp/downloads")
os.makedirs(DOWNLOAD_DIR, exist_ok=True)
jobs = {}
_pending = {}

def set_progress(job_id, status, name="", done=0, total=0, speed=0, message=""):
    pct = int(done * 100 / total) if total else 0
    jobs[job_id] = {"status": status, "name": name, "percent": min(pct, 100),
                    "done_mb": round(done/1048576, 1), "total_mb": round(total/1048576, 1),
                    "speed_mb": round(speed/1048576, 1), "message": message}

def safe_name(name, ext="mp4"):
    name = unquote(str(name or "video")).strip()
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', ' ', name)
    name = re.sub(r'\s+', ' ', name).strip(' .') or 'video'
    if not name.lower().endswith('.' + ext):
        name = re.sub(r'\.[A-Za-z0-9]{2,5}$', '', name) + '.' + ext
    return name[:180]

def resolve_pornmz(url):
    """pornmz page -> real mp4 (referer lage, naile promo file dey)."""
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
    page = requests.get(url, headers=headers, timeout=30).text
    m = re.search(r'<title>([^<]+)</title>', page)
    title = m.group(1).replace("&ndash;", "-") if m else "video"
    title = re.sub(r'\s*-\s*Free Porn Video.*$', '', title).strip()
    title = title.replace("[Brazzers] ", "")
    src = re.findall(r'https?://[^"\']+\.mp4[^"\']*', page)
    if not src:
        return None
    return src[0], title, url



def resolve_hubdrive(url):
    """hubdrive.blog/file/<id> page theke direct download link ber kore."""
    m = re.search(r"/file/(\d+)", url)
    if not m:
        return None
    file_id = m.group(1)
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
    sess = requests.Session()
    sess.get(url, headers=headers, timeout=30)
    r = sess.post("https://hubdrive.blog/ajax.php?ajax=direct-download",
                  data={"id": file_id},
                  headers={**headers, "Referer": url,
                           "X-Requested-With": "XMLHttpRequest", "X-Tz": "+6.00"},
                  timeout=30)
    data = r.json()
    if data.get("code") == "200" and data.get("data", {}).get("gd"):
        return data["data"]["gd"], data["data"].get("n") or "video", url
    return None


_UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}

def _page_title(page):
    m = re.search(r'property="og:title" content="([^"]+)"', page) or re.search(r'<title>([^<]+)</title>', page)
    title = m.group(1).strip() if m else "video"
    return re.sub(r'\s*[-|]\s*[^\-|]{2,40}$', '', title).strip() or "video"

def resolve_streamtape(url):
    """Streamtape /v/ ba /e/ page theke get_video direct link."""
    page = requests.get(url, headers=_UA, timeout=30).text
    m = re.search(r"get_video\?id=([\w-]+)&(?:amp;)?expires=(\d+)&(?:amp;)?ip=([\w.]+)&(?:amp;)?token=([\w-]+)", page)
    if not m:
        m2 = re.search(r"(//\S*get_video\?\S+)", page)
        if not m2:
            return None
        direct = "https:" + m2.group(1).replace("&amp;", "&")
    else:
        host = urlparse(url).netloc
        direct = (f"https://{host}/get_video?id={m.group(1)}&expires={m.group(2)}"
                  f"&ip={m.group(3)}&token={m.group(4)}&stream=1")
    return direct, _page_title(page), url

def resolve_doodstream(url):
    """Doodstream sob mirror: /e/<id> page -> pass_md5 -> direct mp4."""
    host = urlparse(url).netloc
    m = re.search(r"/[ed]/([A-Za-z0-9]+)", url)
    if m:
        url = f"https://{host}/e/{m.group(1)}"
    sess = requests.Session()
    page = sess.get(url, headers=_UA, timeout=30).text
    pm = re.search(r"(/pass_md5/[^'\"]+)", page)
    tm = re.search(r"[?&]token=([A-Za-z0-9]+)", page)
    if not pm or not tm:
        return None
    base_url = sess.get(f"https://{host}{pm.group(1)}",
                        headers={**_UA, "Referer": url}, timeout=30).text.strip()
    if not base_url.startswith("http"):
        return None
    rand = "".join(random.choice(string.ascii_letters + string.digits) for _ in range(10))
    direct = f"{base_url}{rand}?token={tm.group(1)}&expiry={int(time.time()*1000)}"
    return direct, _page_title(page), url

_STREAMTAPE_HOSTS = ("streamtape.", "streamta.pe", "stape.", "streamtapeadblock", "tpead.", "tapead", "tapecontent.")
_DOOD_HOSTS = ("dood.", "doodstream.", "d000d.", "d0000d.", "doodstream", "ds2play.", "doodplay.", "dsvplay.", "playmogo.", "my3cloud.", "seen.st", "lulustream.", "luluvids.")


def resolve_vidara(url):
    """vidaraa.cc/e/<filecode> -> /api/stream theke m3u8 direct link."""
    host = urlparse(url).netloc
    filecode = urlparse(url).path.rstrip("/").split("/")[-1]
    r = requests.post(f"https://{host}/api/stream",
                      json={"filecode": filecode, "device": "desktop", "codecs": []},
                      headers={**_UA, "Referer": url}, timeout=30)
    data = r.json()
    if data.get("streaming_url"):
        return data["streaming_url"], data.get("title") or "video", url
    return None


def resolve_brazz(url):
    """brazz.org page -> iframe player -> relative m3u8 stream."""
    page = requests.get(url, headers=_UA, timeout=30).text
    m = re.search(r'<iframe[^>]+src="([^"]+)"', page)
    if not m:
        return None
    player_url = m.group(1).replace("&amp;", "&")
    player = requests.get(player_url, headers={**_UA, "Referer": url}, timeout=30).text
    sm = re.search(r'src:\s*["\']([^"\']+\.m3u8[^"\']*)["\']', player)
    if not sm:
        return None
    tm = re.search(r'<title>([^<]+)</title>', page)
    title = tm.group(1).strip() if tm else _page_title(page)
    title = re.sub(r'^Brazz\.Org\s*[-|]\s*', '', title, flags=re.I).strip()
    return urljoin(player_url, sm.group(1)), title or "video", player_url


def resolve_xdl(url):
    """xdl.my.id download.php page -> Direct Download POST -> final file URL + real name."""
    sess = requests.Session()
    sess.headers.update(_UA)
    page = sess.get(url, timeout=30).text
    nm = re.search(r'Download Ready.*?>\s*([^<]+\.(?:mp4|mkv|webm|mp3|zip))', page, re.S | re.I)
    name = nm.group(1).strip() if nm else None
    r = sess.post(url, data={"download": "1"}, headers={"Referer": url},
                  stream=True, timeout=60)
    final = r.url
    disp = r.headers.get("Content-Disposition", "")
    fm = re.search(r'filename\*?=(?:UTF-8\'\')?"?([^";]+)"?', disp)
    if fm:
        name = unquote(fm.group(1)).strip()
    ok = "video" in r.headers.get("Content-Type", "") or bool(fm)
    r.close()
    if not ok or final == url:
        return None
    return final, name, url


def resolve_howblogs(url):
    """howblogs.xyz link page -> vitore thaka supported mirror (Vidara/Streamtape/Dood) resolve."""
    page = requests.get(url, headers=_UA, timeout=30).text
    links = [l.strip() for l in re.findall(r'href="(https?://[^"]+)"', page)]
    # real name: megaup/multiup link-e file name thake
    name = None
    for link in links:
        m = re.search(r'/([^/]+\.(?:mp4|mkv|webm))$', urlparse(link).path, re.I)
        if m:
            name = unquote(m.group(1)); break
    for link in links:
        host = urlparse(link).netloc.lower()
        try:
            if "vidara" in host:
                r = resolve_vidara(link)
            elif any(h in host for h in _STREAMTAPE_HOSTS):
                r = resolve_streamtape(link)
            elif any(h in host for h in _DOOD_HOSTS):
                r = resolve_doodstream(link)
            else:
                continue
        except Exception:
            continue
        if r:
            stream, title, referer = r
            return stream, name or title, referer
    return None


def resolve_jalsha(url):
    """jalshamoviez server/file page -> Server 1 direct mp4 + real name."""
    m = re.search(r'/(?:server|file|download)/(\d+)', url)
    if not m:
        return None
    fid = m.group(1)
    sess = requests.Session()
    sess.headers.update(_UA)
    page = sess.get(url, timeout=30).text
    tm = re.search(r'<title>([^<]+)</title>', page)
    name = tm.group(1).strip() if tm else None
    host = urlparse(url).netloc
    dl = f"https://{host}/download/{fid}/server_1"
    r = sess.get(dl, headers={"Referer": url}, stream=True, timeout=60)
    final = r.url
    ok = "video" in r.headers.get("Content-Type", "")
    r.close()
    if not ok:
        return None
    return final, name, url


def resolve_uplinks(url):
    """uplinks24 view page -> Unlock POST -> vitore supported mirror resolve."""
    sess = requests.Session()
    sess.headers.update(_UA)
    page = sess.get(url, timeout=30).text
    m = re.search(r'name="(_csrf_token_[^"]+)" value="([^"]+)"', page)
    if m:
        page = sess.post(url, data={m.group(1): m.group(2)},
                         headers={"Referer": url}, timeout=30).text
    links = [l.strip() for l in re.findall(r'href="(https?://[^"]+)"', page)]
    name = None
    for link in links:
        fm = re.search(r'/([^/]+\.(?:mp4|mkv|webm))$', urlparse(link).path, re.I)
        if fm:
            name = unquote(fm.group(1)); break
    for link in links:
        host = urlparse(link).netloc.lower()
        try:
            if "vidara" in host:
                r = resolve_vidara(link)
            elif any(h in host for h in _STREAMTAPE_HOSTS):
                r = resolve_streamtape(link)
            elif any(h in host for h in _DOOD_HOSTS):
                r = resolve_doodstream(link)
            else:
                continue
        except Exception:
            continue
        if r:
            stream, title, referer = r
            return stream, name or title, referer
    return None


def resolve_gdxshare(url):
    """gdxshare file page -> R2 mirror -> Turbo Download direct file + real name."""
    sess = requests.Session()
    sess.headers.update(_UA)
    page = sess.get(url, timeout=30).text
    tm = re.search(r'<title>([^<]+)</title>', page)
    name = re.sub(r'\s*\|.*$', '', tm.group(1)).strip() if tm else None
    m = re.search(r'href="(https://[^"]+/file/r2/[^"]+)"', page)
    if not m:
        return None
    r2page = sess.get(m.group(1), headers={"Referer": url}, timeout=30).text
    dm = re.search(r'href="(https://[^"]+/download\?[^"]+)"', r2page)
    if not dm:
        return None
    r = sess.get(dm.group(1), headers={"Referer": m.group(1)}, stream=True, timeout=60)
    final = r.url
    ok = "video" in r.headers.get("Content-Type", "") or "octet" in r.headers.get("Content-Type", "")
    r.close()
    if not ok:
        return None
    return final, name, url

def resolve_techzed(url):
    """techzed view page -> vitore thaka gdxshare mirror resolve."""
    page = requests.get(url, headers=_UA, timeout=30).text
    links = [l.strip() for l in re.findall(r'href="(https?://[^"]+)"', page)]
    links += [l.strip() for l in re.findall(r'(https?://[^\s<"]+)', re.sub(r'<[^>]+>', ' ', page))]
    for link in links:
        if "gdxshare" in urlparse(link).netloc.lower():
            try:
                r = resolve_gdxshare(link)
            except Exception:
                continue
            if r:
                return r
    return None


def resolve_kvs(url):
    """KVS player page (xozilla type): video_url/video_alt_url theke 720p ba tar niche best."""
    page = requests.get(url, headers=_UA, timeout=30).text
    opts = []
    for key in ("video_url", "video_alt_url", "video_alt_url2", "video_alt_url3"):
        m = re.search(key + r":\s*'([^']+)'", page)
        tm = re.search(key + r"_text:\s*'(\d+)p", page)
        if m:
            opts.append((int(tm.group(1)) if tm else 0, m.group(1).replace("&amp;", "&")))
    if not opts:
        return None
    under = [o for o in opts if o[0] <= 720]
    quality, stream = max(under or opts)
    tm = re.search(r'<title>([^<]+)</title>', page)
    name = re.sub(r'\s*/\s*\S+\.(?:com|net|org)\s*$', '', tm.group(1)).strip() if tm else None
    return stream, name, url

def resolve_generic_page(url):
    """Jekono video page: HTML theke og:video / video src / mp4 / m3u8
    source ber kore, referer shoho download-er jonno."""
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
    page = requests.get(url, headers=headers, timeout=30).text
    m = re.search(r'<title>([^<]+)</title>', page)
    title = m.group(1).strip() if m else "video"
    # Pipe-er por site name thake, dash-er por asol title-o thakte pare —
    # dash suffix sudhu tokhoni kata hobe jokhon seta site name mone hoy
    title = re.sub(r'\s*\|\s*[^|]{2,40}$', '', title).strip() or "video"
    dm = re.search(r'\s*-\s*([^-]{2,40})$', title)
    if dm and ('.' in dm.group(1) or len(dm.group(1).split()) <= 2):
        title = title[:dm.start()].strip() or title
    title = re.sub(r'\s+\S+\.(?:com|net|org|xyz|top|in|mobi)$', '', title, flags=re.I).strip() or title
    # Page-e Vidara/Streamtape/Dood embed thakle seta resolve koro
    for embed in re.findall(r'<iframe[^>]+src="([^"]+)"', page):
        ehost = urlparse(embed).netloc.lower()
        try:
            if "vidara" in ehost:
                r = resolve_vidara(embed)
            elif any(h in ehost for h in _STREAMTAPE_HOSTS):
                r = resolve_streamtape(embed)
            elif any(h in ehost for h in _DOOD_HOSTS):
                r = resolve_doodstream(embed)
            else:
                continue
        except Exception:
            continue
        if r:
            stream, etitle, ereferer = r
            return stream, title if title != "video" else etitle, ereferer
    patterns = [
        r'property="og:video(?::url)?" content="([^"]+)"',
        r'<video[^>]+src="([^"]+)"',
        r'<source[^>]+src="([^"]+)"',
        r'https?://[^"\']+\.m3u8[^"\']*',
        r'https?://[^"\']+\.mp4[^"\']*',
        r'setVideoUrl(?:High|Low)?\(["\']([^"\']+)',
        r'file\s*:\s*["\'](https?://[^"\']+)',
        r'sources?\s*:\s*\[\{[^}]*["\']?(https?://[^"\'\s]+)',
        r'player\.src\(["\']([^"\']+)',
    ]
    for pat in patterns:
        m = re.search(pat, page, re.I)
        if m:
            src = m.group(1) if m.groups() else m.group(0)
            return src.replace("&amp;", "&"), title, url
    return None


def _is_real_media(path):
    try:
        if os.path.getsize(path) < 100000:
            return False
        with open(path, "rb") as f:
            head = f.read(512)
        if b"<html" in head.lower() or b"<!doctype" in head.lower():
            return False
        return True
    except Exception:
        return False


def _parallel_download(url, out_path, referer, job_id, name):
    import concurrent.futures, threading
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36", "Accept": "*/*"}
    if referer:
        headers["Referer"] = referer
    try:
        r = requests.get(url, headers={**headers, "Range": "bytes=0-0"},
                         cookies=_COOKIES.get(url), stream=True, timeout=30)
        if r.status_code != 206 or "text/html" in r.headers.get("Content-Type", ""):
            return False
        total = int(r.headers.get("Content-Range", "/0").split("/")[-1] or 0)
        r.close()
    except Exception:
        return False
    if total < 20 * 1024 * 1024:
        return False
    parts = 8
    chunk = total // parts
    done = [0]; lock = threading.Lock(); t0 = time.time()
    with open(out_path, "wb") as f:
        f.truncate(total)
    def fetch(i):
        start = i * chunk
        end = total - 1 if i == parts - 1 else (i + 1) * chunk - 1
        with requests.get(url, headers={**headers, "Range": f"bytes={start}-{end}"},
                          cookies=_COOKIES.get(url), stream=True, timeout=120) as r:
            r.raise_for_status()
            with open(out_path, "r+b") as f:
                f.seek(start)
                for data in r.iter_content(1024 * 1024):
                    f.write(data)
                    with lock:
                        done[0] += len(data)
                        if job_id:
                            set_progress(job_id, "downloading", name, done[0], total,
                                         done[0] / max(time.time() - t0, 0.1))
    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=parts) as ex:
            list(ex.map(fetch, range(parts)))
    except Exception:
        return False
    return _is_real_media(out_path)

def download_stream(url, out_path, referer=None, job_id=None, name=''):
    # Age yt-dlp + browser impersonation diye try (Cloudflare/referer check
    # bypass-e kaj kore), fail korle direct requests.
    if not re.search(r'\.(aspx|php)(\?|$)', url, re.I):
        cmd = [sys.executable, "-m", "yt_dlp", "--no-warnings", "--no-playlist",
               "-f", "bv*[vcodec^=avc1]+ba/b[vcodec^=avc1]/b",
               "--no-check-certificate", "--impersonate", "chrome", "-o", out_path, url]
        if referer:
            cmd += ["--add-header", f"Referer:{referer}"]
        if _run_ytdlp(cmd, job_id, name) == 0 and _is_real_media(out_path):
            return out_path
    if _parallel_download(url, out_path, referer, job_id, name):
        return out_path
    # curl_cffi browser impersonation try
    try:
        from curl_cffi import requests as cffi_requests
        headers = {"Accept": "*/*"}
        if referer:
            headers["Referer"] = referer
        with cffi_requests.get(url, headers=headers, cookies=_COOKIES.get(url),
                               impersonate="chrome", stream=True, timeout=60) as r:
            if r.status_code == 200 and "text/html" not in r.headers.get("Content-Type", ""):
                total = int(r.headers.get("Content-Length") or 0)
                done = 0; t0 = time.time()
                with open(out_path, "wb") as f:
                    for chunk in r.iter_content(1024 * 1024):
                        f.write(chunk); done += len(chunk)
                        if job_id:
                            set_progress(job_id, "downloading", name, done, total,
                                         done / max(time.time()-t0, 0.1))
                if _is_real_media(out_path):
                    return out_path
    except Exception:
        pass
    # Kichu host (filebin) browser UA-te HTML verification page dey,
    # curl UA-te asol file dey — tai 2 rokom UA diye try.
    for ua in ["Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36",
               "curl/8.5.0"]:
        headers = {"User-Agent": ua, "Accept": "*/*"}
        if referer:
            headers["Referer"] = referer
        with requests.get(url, headers=headers, cookies=_COOKIES.get(url), stream=True, timeout=60) as r:
            r.raise_for_status()
            if "text/html" in r.headers.get("Content-Type", ""):
                continue
            total = int(r.headers.get("Content-Length") or 0)
            done = 0; t0 = time.time()
            with open(out_path, "wb") as f:
                for chunk in r.iter_content(1024 * 1024):
                    f.write(chunk); done += len(chunk)
                    if job_id:
                        set_progress(job_id, "downloading", name, done, total,
                                     done / max(time.time()-t0, 0.1))
            break
    else:
        raise RuntimeError("Site video na diye HTML page dicche (block/referer check)")
    if not _is_real_media(out_path):
        raise RuntimeError("Download howa file asol video na (HTML/block page)")
    return out_path


def _run_ytdlp(cmd, job_id=None, name=""):
    """yt-dlp chaliye [download] x% line theke progress update kore."""
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, bufsize=1)
    last_err = []
    for line in proc.stdout:
        last_err.append(line)
        m = re.search(r"\[download\]\s+([\d.]+)% of\s+~?([\d.]+)(KiB|MiB|GiB).*?at\s+([\d.]+)(KiB|MiB|GiB)/s", line)
        if m and job_id:
            mult = {"KiB": 1024, "MiB": 1048576, "GiB": 1073741824}
            total = float(m.group(2)) * mult[m.group(3)]
            speed = float(m.group(4)) * mult[m.group(5)]
            set_progress(job_id, "downloading", name,
                         total * float(m.group(1)) / 100, total, speed)
    proc.wait()
    _run_ytdlp.last_output = "".join(last_err)
    return proc.returncode


_COOKIES = {}

def resolve_thepornbang(url):
    sess = requests.Session()
    r = sess.get(url, headers=_UA, timeout=30)
    page = r.text
    streams = re.findall(r'https?://[^"\' ]+/get_stream/[^"\' ]+-(\d+)\.mp4[^"\' ]*', page)
    links = re.findall(r'(https?://[^"\' ]+/get_stream/[^"\' ]+-(\d+)\.mp4[^"\' ]*)', page)
    if not links:
        return None
    links = [(u.replace("&amp;", "&"), int(q)) for u, q in links]
    under = [x for x in links if x[1] <= 720]
    best = max(under or links, key=lambda x: x[1])
    m = re.search(r"<title>([^<]+)</title>", page, re.I)
    title = m.group(1).strip() if m else "video"
    return best[0], title, url


def resolve_pornone(url):
    r = requests.get(url, headers=_UA, timeout=30)
    page = r.text
    links = re.findall(r'(https?://[^"\' ]+/vid2/[^"\' ]+_(\d+)x(\d+)_[^"\' ]+\.mp4[^"\' ]*)', page)
    if not links:
        return None
    links = [(u.replace("&amp;", "&"), int(h)) for u, w, h in links]
    under = [x for x in links if x[1] <= 720]
    best = max(under or links, key=lambda x: x[1])
    m = re.search(r"<title>([^<]+)</title>", page, re.I)
    title = re.sub(r"\s*[\u2014-]\s*PornOne.*$", "", m.group(1)).strip() if m else "video"
    return best[0], title, url


def resolve_xfilesharing(url):
    sess = requests.Session()
    r = sess.get(url, headers=_UA, timeout=30)
    page = r.text
    m = re.search(r"<title>(?:Download )?([^<]+)</title>", page, re.I)
    title = m.group(1).strip() if m else "video"
    fid = urlparse(url).path.strip("/").split("/")[-1]
    for op in ("download2", "download1"):
        try:
            r2 = sess.post(r.url, data={"op": op, "id": fid, "rand": "",
                           "referer": "", "method_free": "Free Download"},
                           headers={**_UA, "Referer": r.url},
                           timeout=30, allow_redirects=False)
            loc = r2.headers.get("Location", "")
            if loc and ".mp4" in loc:
                return loc, title, url
            links = re.findall(r'href="([^"]+\.mp4[^"]*)"', r2.text)
            if links:
                return links[0].replace("&amp;", "&"), title, url
        except Exception:
            pass
    return None

def download(url, custom_name, job_id=None):
    # xhcdn AV1 variant -> H264 variant (480p.av1.mp4.m3u8 -> 720p.mp4.m3u8)
    if "xhcdn" in url and ".av1" in url:
        url = url.replace(".av1.mp4.m3u8", ".h264.mp4.m3u8")
    referer = None
    title = None
    direct = False
    if "pornmz." in urlparse(url).netloc:
        resolved = resolve_pornmz(url)
        if resolved:
            url, title, referer = resolved
            direct = True
    if "hubdrive." in urlparse(url).netloc:
        resolved = resolve_hubdrive(url)
        if resolved:
            url, title, referer = resolved
            direct = True
    host = urlparse(url).netloc.lower()
    if "vkuser" in host or "okcdn" in host:
        direct = True
    if "frdl" in host or "flash-files" in host:
        resolved = resolve_xfilesharing(url)
        if resolved:
            url, title, referer = resolved; direct = True
    if "pornone" in host:
        resolved = resolve_pornone(url)
        if resolved:
            url, title, referer = resolved; direct = True
    if "thepornbang" in host:
        resolved = resolve_thepornbang(url)
        if resolved:
            url, title, referer = resolved; direct = True
    if any(h in host for h in _STREAMTAPE_HOSTS):
        resolved = resolve_streamtape(url)
        if resolved:
            url, title, referer = resolved
            direct = True
    if any(h in host for h in _DOOD_HOSTS):
        resolved = resolve_doodstream(url)
        if resolved:
            url, title, referer = resolved
            direct = True
    if "vidara" in host:
        resolved = resolve_vidara(url)
        if resolved:
            url, title, referer = resolved
            direct = True
    if "brazz." in host:
        resolved = resolve_brazz(url)
        if resolved:
            url, title, referer = resolved
            direct = True
    if "xdl." in host:
        resolved = resolve_xdl(url)
        if resolved:
            url, title, referer = resolved
            direct = True
    if "howblogs." in host:
        resolved = resolve_howblogs(url)
        if resolved:
            url, title, referer = resolved
            direct = True
    if "jalshamoviez" in host:
        resolved = resolve_jalsha(url)
        if resolved:
            url, title, referer = resolved
            direct = True
    if "uplinks" in host:
        resolved = resolve_uplinks(url)
        if resolved:
            url, title, referer = resolved
            direct = True
    if "gdxshare" in host:
        resolved = resolve_gdxshare(url)
        if resolved:
            url, title, referer = resolved
            direct = True
    if "xozilla" in host:
        resolved = resolve_kvs(url)
        if resolved:
            url, title, referer = resolved
            direct = True
    if "techzed" in host:
        resolved = resolve_techzed(url)
        if resolved:
            url, title, referer = resolved
            direct = True
    if re.search(r'\.(aspx|php)(\?|$)', url, re.I):
        try:
            with requests.get(url, headers=_UA, stream=True, timeout=30) as r:
                disp = r.headers.get("Content-Disposition", "")
                fm = re.search(r'filename\*?=(?:UTF-8\'\')?"?([^";]+)"?', disp)
                if fm and not title:
                    title = unquote(fm.group(1)).strip()
                if "video" in r.headers.get("Content-Type", "") or fm:
                    direct = True
        except Exception:
            pass
    if ("pixeldrain" in host or "filebin" in host) and not title and not custom_name:
        try:
            r = requests.get(url, headers={**_UA, "Range": "bytes=0-0"},
                             stream=True, timeout=30, allow_redirects=True)
            cd = r.headers.get("Content-Disposition", "")
            fm = re.search(r"filename\*=UTF-8''([^;]+)", cd) or re.search(r'filename="?([^";]+)"?', cd)
            if fm:
                title = unquote(fm.group(1)).strip()
            r.close()
        except Exception:
            pass
    ytdlp_format = None
    if "noodlemagazine" in host:
        ytdlp_format = "bv*[height<=720][vcodec^=avc1]+ba/b[height<=720][vcodec^=avc1]/bv*[height<=720]+ba/b[height<=720]/b"
    if "noodlemagazine" in host and not title:
        try:
            title = _page_title(requests.get(url, headers=_UA, timeout=30).text)
        except Exception:
            pass
    xhamster_urls = None
    if re.search(r'(xhamster\d*\.|xhms\.pro|xhday\.com|xhvid\.com)', host):
        ytdlp_format = "bv*[height<=720][vcodec^=avc1]+ba/b[height<=720][vcodec^=avc1]/bv*[height<=720]+ba/b[height<=720]/b"
        path = urlparse(url).path
        xhamster_urls = [f"https://{m}{path}" for m in
                         ("xhamster.desi", "xhms.pro", "xhvid.com",
                          "xhamster.com", "xhamster.one", "xhday.com")]
        if url not in xhamster_urls:
            xhamster_urls.insert(0, url)
        if not title:
            for mirror in xhamster_urls:
                try:
                    t = _page_title(requests.get(mirror, headers=_UA, timeout=20).text)
                    if t and t != "video":
                        title = t; break
                except Exception:
                    continue
        if not title:
            slug = re.sub(r'-[A-Za-z0-9]{6,}$', '', os.path.basename(path))
            title = slug.replace("-", " ").strip().title() or None
    if "neporn" in host:
        ytdlp_format = "bv*[height<=720][vcodec^=avc1]+ba/b[height<=720][vcodec^=avc1]/bv*[height<=720]+ba/b[height<=720]/b"
        if not title:
            try:
                t = _page_title(requests.get(url, headers=_UA, timeout=30).text)
                title = re.sub(r'^Video,\s*', '', t).strip() or t
            except Exception:
                pass
    if "wowxxx" in host:
        ytdlp_format = "bv*[height<=720][vcodec^=avc1]+ba/b[height<=720][vcodec^=avc1]/bv*[height<=720]+ba/b[height<=720]/b"
        try:
            page = requests.get(url, headers=_UA, timeout=30).text
            tm = re.search(r'<title>([^<]+)</title>', page)
            if tm and not title:
                title = re.sub(r'\s*\|.*$', '', tm.group(1)).strip()
        except Exception:
            pass
    name = safe_name(custom_name or title or os.path.basename(urlparse(url).path) or "video")
    out_path = os.path.join(DOWNLOAD_DIR, uuid.uuid4().hex[:8] + "-" + name)
    if direct or re.search(r'\.(mp4|mkv|webm|mp3|zip)(\?|$)', url, re.I):
        download_stream(url, out_path, referer, job_id, name)
    else:
        rc = 1
        for try_url in (xhamster_urls or [url]):
            cmd = [sys.executable, "-m", "yt_dlp", "--no-warnings", "--no-playlist",
                   "--no-check-certificate", "--impersonate", "chrome", "-o", out_path, try_url]
            if ytdlp_format:
                cmd[3:3] = ["-f", ytdlp_format]
            rc = _run_ytdlp(cmd, job_id, name)
            if rc == 0:
                break
            cmd.remove("--impersonate"); cmd.remove("chrome")
            rc = _run_ytdlp(cmd, job_id, name)
            if rc == 0:
                break
        if rc != 0:
            # yt-dlp fail korle page scrape kore stream ber korar try
            resolved = resolve_generic_page(url)
            if not resolved:
                raise RuntimeError(_run_ytdlp.last_output.strip()[-500:])
            stream_url, page_title, page_referer = resolved
            if not custom_name and not title:
                name = safe_name(page_title)
                out_path = os.path.join(DOWNLOAD_DIR, uuid.uuid4().hex[:8] + "-" + name)
            return download_stream(stream_url, out_path, page_referer, job_id, name), name
    if not os.path.isfile(out_path) or os.path.getsize(out_path) == 0:
        raise RuntimeError("Download fail: file pawa jay nai")
    return out_path, name

class _ProgressFile:
    def __init__(self, path, job_id, name):
        self.f = open(path, "rb"); self.total = os.path.getsize(path)
        self.done = 0; self.job_id = job_id; self.name = name; self.t0 = time.time()
    def read(self, size=-1):
        chunk = self.f.read(size)
        self.done += len(chunk)
        if self.job_id:
            set_progress(self.job_id, "uploading", self.name, self.done, self.total,
                         self.done / max(time.time()-self.t0, 0.1))
        return chunk
    def __len__(self):
        return self.total
    def close(self):
        self.f.close()



def _video_meta(path):
    """ffprobe diye duration/width/height + thumbnail, Telegram-e play howar jonno."""
    duration = width = height = 0
    thumb = None
    codec = ""
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "quiet", "-print_format", "json",
             "-show_format", "-show_streams", path],
            capture_output=True, text=True, timeout=60)
        data = json.loads(out.stdout or "{}")
        duration = int(float(data.get("format", {}).get("duration", 0)))
        for st in data.get("streams", []):
            if st.get("codec_type") == "video":
                codec = st.get("codec_name", "")
                width = int(st.get("width", 0)); height = int(st.get("height", 0))
                if not duration:
                    duration = int(float(st.get("duration", 0)))
                break
    except Exception:
        pass
    try:
        thumb = path + ".thumb.jpg"
        at = max(1, duration // 10) if duration else 1
        subprocess.run(["ffmpeg", "-y", "-ss", str(at), "-i", path,
                        "-frames:v", "1", "-vf", "scale=320:-1", thumb],
                       capture_output=True, timeout=60)
        if not (os.path.isfile(thumb) and os.path.getsize(thumb) > 0):
            thumb = None
    except Exception:
        thumb = None
    return duration, width, height, thumb, codec

async def _upload_as_doc(message):
    try:
        from plugins.database.database import db
        data = await db.get_user_data(message.chat.id)
        return bool(data and data.get("upload_as_doc", False))
    except Exception:
        return False


_last_edit = {}
async def _repo_progress(current, total, message, start):
    now = time.time()
    if now - _last_edit.get(message.id, 0) < 2 and current != total:
        return
    _last_edit[message.id] = now
    pct = round(current * 100 / total, 1) if total else 0
    speed = round(current / 1048576 / max(1, now - start), 1)
    eta = int((total - current) / 1048576 / speed) if speed else 0
    try:
        await message.edit_text(
            f"⬆️ Uploading To Telegram\n"
            f"┣📦 Progress : {pct}%\n"
            f"┣ ✅ Done : {round(current/1048576,1)} MB\n"
            f"┣ 📁 Total : {round(total/1048576,1)} MB\n"
            f"┣ 🚀 Speed : {speed} MB/s\n"
            f"┗ 🕒 Time Left : ~{eta} Sec")
    except Exception as e:
        print("progress error:", e)

_SUPPORTED = ("pornmz", "hubdrive", "vidara", "brazz.", "xdl.", "howblogs",
              "jalshamoviez", "uplinks", "gdxshare", "techzed", "xozilla",
              "noodlemagazine", "xhamster", "xhms.pro", "xhday.com", "xhvid.com",
              "wowxxx", "neporn", "pornone", "vkuser", "okcdn", "frdl", "flash-files", "porneec", "bindasmood", "uncut99",
              "masafun", "aagmaal", "btspro", "filebin", "pixeldrain")

def _supported(url):
    host = urlparse(url).netloc.lower()
    if any(h in host for h in _STREAMTAPE_HOSTS + _DOOD_HOSTS):
        return True
    if any(h in host for h in _SUPPORTED):
        return True
    return bool(re.search(r"\.(aspx|php|m3u8|mp4|mkv|webm|mp3|zip)(\?|$)", url, re.I))

def _bar(pct):
    filled = int(pct / 10)
    return "█" * filled + "░" * (10 - filled)

print("✅ site_dl plugin loaded")

@Client.on_message(filters.private & filters.regex(r"https?://\S+"), group=-1)
async def site_dl(bot, message: Message):
    print("site_dl handler:", (message.text or "")[:80])
    text = message.text or ""
    m = re.search(r"https?://\S+", text)
    if not m:
        return
    url = m.group(0)
    if not _supported(url):
        return  # ager echo handler handle korbe
    custom = text[m.end():].strip() or None
    pid = uuid.uuid4().hex[:8]
    _pending[pid] = (url, custom, message)
    buttons = InlineKeyboardMarkup([
        [InlineKeyboardButton("📁 0 - unknown mp4", callback_data=f"site_dl_video:{pid}")],
        [InlineKeyboardButton("🎵 ᴍᴘ𝟹 (64 ᴋʙᴘs)", callback_data=f"site_dl_mp364:{pid}"),
         InlineKeyboardButton("🎵 ᴍᴘ𝟹 (128 ᴋʙᴘs)", callback_data=f"site_dl_mp3128:{pid}")],
        [InlineKeyboardButton("🎵 ᴍᴘ𝟹 (320 ᴋʙᴘs)", callback_data=f"site_dl_mp3320:{pid}")],
        [InlineKeyboardButton("🔒 ᴄʟᴏsᴇ", callback_data=f"site_dl_close:{pid}")],
    ])
    await message.reply_text(
        f"{url}\n\n<b>Sᴇʟᴇᴄᴛ Yᴏᴜʀ Fᴏʀᴍᴀᴛ 👇</b>\n\n"
        "🎬 **Vɪᴅᴇᴏ = Uᴘʟᴏᴀᴅ As Sᴛʀᴇᴀᴍᴀʙʟᴇ**\n\n"
        "🥇 **Pᴏᴡᴇʀᴇᴅ Bʏ :** @shakib2016",
        reply_markup=buttons, disable_web_page_preview=True)
    raise StopPropagation

@Client.on_callback_query(filters.regex(r"^site_dl_(video|file|mp364|mp3128|mp3320|close):"), group=-1)
async def site_dl_callback(bot, query):
    action, pid = query.data.split(":", 1)[0], query.data.split(":", 1)[1]
    mode = action.replace("site_dl_", "")
    pending = _pending.pop(pid, None)
    if action == "site_dl_close" or not pending:
        await query.message.delete()
        return
    url, custom, message = pending
    await query.answer("Download Starting...")

    job_id = uuid.uuid4().hex[:8]
    status = query.message
    set_progress(job_id, "downloading", custom or "Video.mp4", 0, 0, 0)
    await status.edit_text("⬇️ Downloading\n┣📦 Progress : 0%\n┣ ✅ Done : 0 MB\n┣ 📁 Total : 0 MB\n┣ 🚀 Speed : 0 MB/s\n┗ 🕒 Time Left : ~0 Sec")
    last = {"t": 0, "txt": ""}
    async def watcher():
        while True:
            await asyncio.sleep(3)
            j = jobs.get(job_id)
            if not j or j["status"] in ("done", "error"):
                return
            label = "⬇️ Downloading" if j["status"] == "downloading" else "⏳ Processing"
            eta = int((j["total_mb"] - j["done_mb"]) / j["speed_mb"]) if j["speed_mb"] else 0
            txt = (f"{label}\n📁 {j['name']}\n"
                   f"┣📦 Progress : {j['percent']}%\n"
                   f"┣ ✅ Done : {j['done_mb']} MB\n"
                   f"┣ 📁 Total : {j['total_mb']} MB\n"
                   f"┣ 🚀 Speed : {j['speed_mb']} MB/s\n"
                   f"┗ 🕒 Time Left : ~{eta} Sec")
            if txt != last["txt"]:
                last["txt"] = txt
                try:
                    await status.edit_text(txt)
                except Exception:
                    pass
    task = asyncio.create_task(watcher())
    try:
        path, name = await asyncio.to_thread(download, url, custom, job_id)
    except Exception as e:
        task.cancel()
        await status.edit_text(f"❌ Error: {str(e)[-300:]}")
        raise StopPropagation
    task.cancel()
    size_mb = round(os.path.getsize(path) / 1048576, 1)
    up_last = {"t": 0, "start": time.time()}
    async def up_progress(current, total):
        now = time.time()
        if now - up_last["t"] < 2:
            return
        up_last["t"] = now
        pct = int(current * 100 / total) if total else 0
        try:
            speed = round(current / 1048576 / max(1, now - up_last["start"]), 1)
            eta = int((total - current) / 1048576 / speed) if speed else 0
            await status.edit_text(f"⬆️ Uploading To Telegram\n📁 {name}\n"
                f"┣📦 Progress : {pct}%\n┣ ✅ Done : {round(current/1048576,1)} MB\n"
                f"┣ 📁 Total : {size_mb} MB\n┣ 🚀 Speed : {speed} MB/s\n┗ 🕒 Time Left : ~{eta} Sec")
        except Exception:
            pass
    try:
        await status.edit_text(f"⬆️ Uploading To Telegram\n📁 {name}\n┣📦 Progress : 0%\n┣ ✅ Done : 0 MB\n┣ 📁 Total : {size_mb} MB\n┣ 🚀 Speed : 0 MB/s\n┗ 🕒 Time Left : ~0 Sec")
        if mode.startswith("mp3"):
            bitrate = mode.replace("mp3", "") + "k"
            mp3_path = path.rsplit(".", 1)[0] + ".mp3"
            await asyncio.to_thread(subprocess.run,
                ["ffmpeg", "-y", "-i", path, "-vn", "-b:a", bitrate, mp3_path],
                capture_output=True, timeout=600)
            mp3_name = name.rsplit(".", 1)[0] + ".mp3"
            await message.reply_audio(mp3_path, caption=mp3_name, file_name=mp3_name,
                                      progress=_repo_progress, progress_args=(status, time.time()))
            os.remove(mp3_path)
        elif mode == "file" or not await _upload_as_doc(message):
            await message.reply_document(path, caption=name, file_name=name,
                                         progress=_repo_progress, progress_args=(status, time.time()))
        elif name.lower().endswith((".mp4", ".mkv", ".webm", ".mov")):
            duration, width, height, thumb, codec = await asyncio.to_thread(_video_meta, path)
            await message.reply_video(path, caption=name, file_name=name,
                                      duration=duration, width=width, height=height,
                                      thumb=thumb, supports_streaming=True,
                                      progress=_repo_progress, progress_args=(status, time.time()))
            if thumb:
                try:
                    os.remove(thumb)
                except Exception:
                    pass
        else:
            await message.reply_document(path, caption=name, file_name=name,
                                         progress=_repo_progress, progress_args=(status, time.time()))
        await status.delete()
    except Exception as e:
        await status.edit_text(f"❌ Upload error: {str(e)[-300:]}")
    finally:
        jobs.pop(job_id, None)
        try:
            os.remove(path)
        except Exception:
            pass
    raise StopPropagation
