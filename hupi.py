import discord
from discord.ext import commands
from discord.ext import tasks
from discord.ui import Button, View
from datetime import time, timedelta, timezone,datetime
import yt_dlp
import asyncio
import random
import sys
import os
import json

# 設定權限
# 這是你程式碼的最上方
intents = discord.Intents.default()
intents.members = True          # 這一行絕對不能少！
intents.message_content = True  # 讓機器人能讀取指令
class MusicBot(commands.Bot):
    async def setup_hook(self):
        await self.tree.sync()

bot = MusicBot(command_prefix='!', intents=intents)
TOKEN = os.getenv("DISCORD_TOKEN")
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
json_path = os.path.join(BASE_DIR, 'TAROT_RESPONSES.json')

def parse_duration(duration):
    if duration is None: return "未知"
    
    duration = int(float(duration))
    hours, remainder = divmod(duration, 3600)
    minutes, seconds = divmod(remainder, 60)
    
    if hours > 0:
        return f"{hours}:{minutes:02d}:{seconds:02d}"
    return f"{minutes}:{seconds:02d}"


def load_tarot():
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data
# 全域變數：儲存每個伺服器的播放清單
# 格式: {guild_id: [song_info1, song_info2, ...]}
queues = {}

# ==========================================
#                  配置區
# ==========================================
MORNING_RESPONSES = [
    "早安啊 {name}！今天也要元氣滿滿喔！☀️",
    "早安～你有沒有記得喝杯水呀？(,,・ω・,,)",
    "嗚哇...早安...我還想再睡五分鐘...（戳）",
    "早安！看到 {name} 出現我就開心了 (ﾉ>ω<)ﾉ",
    "早安！今天的早餐打算吃什麼呢？🥪",
    "（揉眼睛）早安早安！今天也是開心的一天٩(｡・ω・｡)و",
    "早安吶~~今天有記得吃藥嗎(｡・ω・｡)"
]

SLEEP_RESPONSES = [
    "晚安~你也要好好休息喔(´▽`) ",
    "晚安!祝你今晚有個好夢喔(｡･ω･｡)ﾉ♡ ",
    "哈啊...晚安zzzz..(¦3[▓▓]",
    "{name}晚安~今天也辛苦了✨ ",
    "晚安~{name}今天也很努力了呢(≧∇≦)ﾉ",
    "晚...安...呼...(●ˇ∀ˇ●)"
]

FOOD_RESPONSES = [
    "便當","7-11","麥當勞","炸雞","肯德基","BBQ","河粉","炸物","東南亞料理","炒飯","義大利麵","早餐店","燉飯","永和豆漿","丼飯",
    "鹽水雞","粥","牛排","拉麵","臭豆腐","餛飩","油飯","餃子","沙拉","泡麵","燒臘","小火鍋","壽司","麵包","關東煮","手搖飲",
    "炸魚薯條","炒粿條","pizza","控肉飯","春捲","牛肉麵","排骨飯","咖哩","三明治","烏龍麵","鍋燒意麵","章魚燒","蕎麥麵","湯圓",
    "飯捲","地瓜球","天婦羅","手做漢堡","刈包","肉圓","胡椒餅","水果","麻糬","粽子","月餅"
    ]

WISH_RESPONSES = [
    "宇宙收到你的願望啦(o゜▽゜)o☆,會實現的!","宇宙看到你的誠心了!他正在努力中!","宇宙聽到啦~你的願望會慢慢實現的!"
]

CHRISTMAS_RESPONSES = [
    "聖誕快樂呀 {name}!今天有沒有收到什麼棒棒的禮物呢？(ﾉ>ω<)ﾉ",
    "叮叮噹～聖誕快樂!今天天氣冷冷的，{name}要記得穿暖暖喔(｡・ω・｡) ",
    "（偷偷塞一顆糖果）聖誕快樂！{name}今年也很努力了呢，要開心喔(,,・ω・,,)",
    "嗚哇...聖誕老人會不會忘記來找我...（戳）不管啦，{name}聖誕快樂!",
    "聖誕快樂～今天打算吃大餐還是跟朋友出去玩呢？✨",
    "聖誕快樂吶~~願{name}的願望都能被聖誕老人看見喔(o゜▽゜)o☆",
    "(戴上聖誕帽)Merry Christmas!看到 {name} 出現就是最棒的聖誕禮物了(≧∇≦)ﾉ",
    "聖誕快樂！祝{name}今晚有個像雪花一樣溫柔的好夢喔(｡･ω･｡)ﾉ♡"
]

WORD_PAIRS = [
    ("牛奶", "豆漿"),
    ("手機", "平板"),
    ("麥當勞", "肯德基"),
    ("西瓜", "哈密瓜"),
    ("口罩", "圍巾"),
    ("電影院", "KTV"),
    ("可樂", "雪碧"),
    ("牙刷", "牙膏"),
    ("貓", "老虎"),
    ("高鐵", "火車"),
]

games = {}

TAROT_RESPONSES = load_tarot()
# 1. 設定鬧鐘時間 (例如晚上 22:30)
tw_tz = timezone(timedelta(hours=8))

ALARM_TIME = time(hour=22, minute=30, tzinfo=tw_tz)

ROLE_ID1=1487820279190388900
ROLE_ID2=1487820036541513788


REMIND_TIMES1 = [
    time(hour=8, minute=0, tzinfo=tw_tz),
    time(hour=18, minute=0, tzinfo=tw_tz)
]

REMIND_TIMES2 = [
    time(hour=0, minute=0, tzinfo=tw_tz),
    time(hour=3, minute=0, tzinfo=tw_tz),
    time(hour=6, minute=0, tzinfo=tw_tz),
    time(hour=9, minute=0, tzinfo=tw_tz),
    time(hour=12, minute=0, tzinfo=tw_tz),
    time(hour=15, minute=0, tzinfo=tw_tz),
    time(hour=18, minute=0, tzinfo=tw_tz),
    time(hour=21, minute=0, tzinfo=tw_tz)
]

REMIND_TIMES3 = [
    time(hour=23, minute=30, tzinfo=tw_tz),
    time(hour=0, minute=0, tzinfo=tw_tz)
]
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
# yt-dlp 設定
ydl_opts = {
    'format': 'bestaudio/best',
    'noplaylist': True,
    'cookiefile': 'cookies.txt' if os.path.exists('cookies.txt') else None,
    'js_runtimes': {'node': {}},  # 指定使用容器內的 nodejs
    'http_headers': {
        'User-Agent': USER_AGENT,
        'Referer': 'https://www.bilibili.com/',
    }
}
FFMPEG_OPTIONS = {
    'before_options': (
        '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5 '
        f'-user_agent "{USER_AGENT}" '
        '-referer "https://www.bilibili.com/"'
    ),
    'options': '-vn'
}
BILIBILI_FFMPEG_HEADERS = (
    ' -headers "Referer: https://www.bilibili.com/\r\n'
    'User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36\r\n"'
)

def check_queue(ctx):
    """檢查清單並播放下一首的輔助函式"""
    if ctx.guild.id in queues and queues[ctx.guild.id]:
        # 取出下一首
        next_song = queues[ctx.guild.id].pop(0)
        
        # 建立音源 (注意：在 after 函式中無法使用 await，所以這裡需要同步處理或用 loop)
        # 為了簡單起見，我們在 play 主程式中處理，這裡只負責觸發
        coro = play_music(ctx, next_song)
        fut = asyncio.run_coroutine_threadsafe(coro, bot.loop)
        try:
            fut.result()
        except:
            pass

async def play_music(ctx, song_data, announce=True):
    url2 = song_data['url']
    vc = ctx.voice_client
    # 關鍵：不要用 from_probe，改用 FFmpegOpusAudio 或 FFmpegPCMAudio
    # 只對 Bilibili 串流附加其所需的 Referer 與 User-Agent。
    # 正確寫法（移除 executable 參數，讓系統使用預設路徑）
    ffmpeg_options = FFMPEG_OPTIONS.copy()
    if song_data.get('is_bilibili'):
        ffmpeg_options['before_options'] += BILIBILI_FFMPEG_HEADERS
    source = discord.FFmpegPCMAudio(url2, **ffmpeg_options)
    
    vc.play(source, after=lambda e: check_queue(ctx))
    if announce:
        message = f"🎵 正在播放: **{song_data['title']}**"
        if ctx.interaction is not None:
            await ctx.channel.send(message)
        else:
            await ctx.send(message)

async def queue_or_play(ctx, song_data, announce=True):
    if ctx.voice_client is None:
        await ctx.author.voice.channel.connect()

    vc = ctx.voice_client
    if ctx.guild.id not in queues:
        queues[ctx.guild.id] = []

    if vc.is_playing() or vc.is_paused():
        queues[ctx.guild.id].append(song_data)
        return False

    await play_music(ctx, song_data, announce=announce)
    return True

class SongChoiceView(discord.ui.View):
    def __init__(self, ctx, songs):
        super().__init__(timeout=120)
        self.ctx = ctx
        self.songs = songs
        self.message = None
        self.pick1.disabled = len(songs) < 1
        self.pick2.disabled = len(songs) < 2
        self.pick3.disabled = len(songs) < 3

    async def interaction_check(self, interaction):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("這不是你的選歌面板。", ephemeral=True)
            return False
        return True

    async def _select_song(self, interaction, index):
        if self.ctx.author.voice is None:
            await interaction.response.edit_message(
                content="請先加入語音頻道，再選擇歌曲。",
                embeds=[],
                view=None
            )
            return

        await interaction.response.defer()
        song = self.songs[index]
        started = await queue_or_play(self.ctx, song, announce=False)
        if started:
            message = f"🎵 已選擇並開始播放：**{song['title']}**"
        else:
            message = f"✅ 已加入待播清單：**{song['title']}**"
        await interaction.edit_original_response(content=message, embeds=[], view=None)

    @discord.ui.button(label="播放 1", style=discord.ButtonStyle.primary)
    async def pick1(self, interaction, button):
        await self._select_song(interaction, 0)

    @discord.ui.button(label="播放 2", style=discord.ButtonStyle.primary)
    async def pick2(self, interaction, button):
        await self._select_song(interaction, 1)

    @discord.ui.button(label="播放 3", style=discord.ButtonStyle.primary)
    async def pick3(self, interaction, button):
        await self._select_song(interaction, 2)

    async def on_timeout(self):
        for item in self.children:
            item.disabled = True
        if self.message:
            try:
                await self.message.edit(view=self)
            except discord.NotFound:
                pass
            except discord.HTTPException as error:
                print(f"無法更新已逾時的選歌訊息：{error}")

#async def play_music(ctx, song_info):
#    """實際執行 FFMPEG 播放的函式"""
#    vc = ctx.voice_client
#    url2 = song_info['url']
#    
#    source = await discord.FFmpegOpusAudio.from_probe(
#        url2, executable="C:/ffmpeg/bin/ffmpeg.exe", **FFMPEG_OPTIONS
#    )
#    
    # 播放完畢後，呼叫 check_queue 檢查下一首
#    vc.play(source, after=lambda e: check_queue(ctx))
#    await ctx.send(f"🎵 正在播放: **{song_info['title']}**")

@bot.command()
async def Play(ctx, *, url:str):
    """搜尋 YouTube；輸入 bili:關鍵字 搜尋 Bilibili，也可貼上影片網址。"""
    await play_request(ctx, url)

@bot.hybrid_command(name="play")
async def play_interactive(ctx, *, url: str):
    """私密顯示前三筆搜尋結果，使用按鈕選擇歌曲。"""
    await play_request(ctx, url)

async def play_request(ctx, url):
    interaction = ctx.interaction
    search_input = url.strip()
    is_url = search_input.lower().startswith(("https://", "http://"))

    if interaction is not None:
        await ctx.defer(ephemeral=True)

    if not ctx.author.voice:
        message = "你必須先加入語音頻道！"
        if interaction is not None:
            return await interaction.edit_original_response(content=message)
        return await ctx.send("你必須先加入語音頻道！")

    if is_url:
        query = search_input
        is_bilibili = "bilibili.com" in search_input.lower() or "b23.tv" in search_input.lower()
        result_limit = 1
    elif search_input.lower().startswith("bili:"):
        query = f"bilisearch{3 if interaction is not None else 1}:{search_input[5:].strip()}"
        is_bilibili = True
        result_limit = 3 if interaction is not None else 1
    else:
        result_limit = 3 if interaction is not None else 1
        query = f"ytsearch{result_limit}:{search_input}"
        is_bilibili = False

    request_ydl_opts = ydl_opts.copy()
    if not is_bilibili:
        request_ydl_opts.pop('http_headers', None)

    async def resolve_songs():
        with yt_dlp.YoutubeDL(request_ydl_opts) as ydl:
            await asyncio.sleep(random.uniform(1, 3))
            loop = asyncio.get_running_loop()
            info = await loop.run_in_executor(None, lambda: ydl.extract_info(query, download=False))

        entries = info.get('entries') if isinstance(info, dict) else None
        if entries is None:
            entries = [info] if info else []

        songs = []
        for entry in entries:
            if not entry:
                continue
            songs.append({
                'url': entry['url'],
                'title': entry.get('title') or '未知標題',
                'duration': parse_duration(entry.get('duration')),
                'thumbnail': entry.get('thumbnail'),
                'webpage_url': entry.get('webpage_url') or entry.get('original_url'),
                'is_bilibili': is_bilibili
            })
            if len(songs) >= result_limit:
                break
        return songs

    try:
        if interaction is None:
            async with ctx.typing():
                songs = await resolve_songs()
        else:
            songs = await resolve_songs()
    except Exception as error:
        message = f"搜尋出錯或找不到影片：{error}"
        if interaction is not None:
            return await interaction.edit_original_response(content=message)
        return await ctx.send(message)

    if not songs:
        message = "沒有找到符合的影片。"
        if interaction is not None:
            return await interaction.edit_original_response(content=message)
        return await ctx.send(message)

    if interaction is not None and not is_url:
        embeds = []
        for index, song in enumerate(songs, 1):
            embed = discord.Embed(
                title=f"{index}. {song['title']}"[:256],
                url=song.get('webpage_url'),
                description=f"時長：{song['duration']}"
            )
            if song.get('thumbnail'):
                embed.set_thumbnail(url=song['thumbnail'])
            embeds.append(embed)

        view = SongChoiceView(ctx, songs)
        view.message = await interaction.edit_original_response(
            content="請選擇要播放的歌曲（只有你看得到）：",
            embeds=embeds,
            view=view
        )
        return

    selected_song = songs[0]
    started = await queue_or_play(ctx, selected_song, announce=interaction is None)
    if not started:
        message = f"✅ 已加入待播清單：**{selected_song['title']}**`({selected_song['duration']})`"
        if interaction is not None:
            await interaction.edit_original_response(content=message)
        else:
            await ctx.send(message)
    elif interaction is not None:
        await interaction.edit_original_response(
            content=f"🎵 正在播放：**{selected_song['title']}**"
        )

# --- 新增功能：暫停/恢復 ---
@bot.command()
async def Pause(ctx):
    if ctx.voice_client and ctx.voice_client.is_playing():
        ctx.voice_client.pause()
        await ctx.send("⏸️ 已暫停播放")

@bot.command()
async def Resume(ctx):
    if ctx.voice_client and ctx.voice_client.is_paused():
        ctx.voice_client.resume()
        await ctx.send("▶️ 繼續播放")

# --- 新增功能：跳過 ---
@bot.command()
async def Skip(ctx):
    if ctx.voice_client and (ctx.voice_client.is_playing() or ctx.voice_client.is_paused()):
        ctx.voice_client.stop() # stop 會自動觸發 after 參數，進而播放下一首
        await ctx.send("⏭️ 已跳過當前歌曲")

# --- 新增功能：查詢清單 ---
@bot.command(name="Q")
async def queue_list(ctx):
    if ctx.guild.id not in queues or not queues[ctx.guild.id]:
        return await ctx.send("目前的待播清單是空的。")
    
    msg = "📋 **待播清單:**\n"
    for i, song in enumerate(queues[ctx.guild.id], 1):
        msg += f"{i}. {song['title']}`[{song['duration']}]`\n"
    await ctx.send(msg)

# --- 新增功能：刪除指定曲目 ---
@bot.command()
async def Remove(ctx, index: int):
    try:
        removed = queues[ctx.guild.id].pop(index - 1)
        await ctx.send(f"🗑️ 已移除: **{removed['title']}**")
    except:
        await ctx.send("找不到該編號的歌曲。")

# --- 新增功能：調整順序 ---
@bot.command()
async def Move(ctx, old_index: int, new_index: int):
    try:
        song = queues[ctx.guild.id].pop(old_index - 1)
        queues[ctx.guild.id].insert(new_index - 1, song)
        await ctx.send(f"↕️ 已將 **{song['title']}** 移動到第 {new_index} 位")
    except:
        await ctx.send("調整順序失敗，請檢查編號。")

@bot.command()
async def Leave(ctx):
    if ctx.voice_client:
        queues[ctx.guild.id] = [] # 清空清單
        await ctx.voice_client.disconnect()
        await ctx.send("👋 已離開頻道並清空清單。")
    else:
        await ctx.send("我目前不在任何語音頻道中。")

#誰是臥底
class WordButtonView(View):
    def __init__(self, channel_id):
        super().__init__(timeout=None)
        self.channel_id = channel_id

    @discord.ui.button(label="查看我的題目", style=discord.ButtonStyle.primary, emoji="🤫")
    async def show_word(self, interaction: discord.Interaction, button: Button):
        game = games.get(self.channel_id)
        if not game or not game["started"]:
            await interaction.response.send_message("目前沒有進行中的遊戲喔！", ephemeral=True)
            return

        user_id = interaction.user.id
        if user_id not in game["roles"]:
            await interaction.response.send_message("你沒有參加這一局的遊戲喔！", ephemeral=True)
            return

        word = game["words"][user_id]
        await interaction.response.send_message(f"你的題目是：**{word}**\n（請不要唸出來，開始描述吧！）", ephemeral=True)

@bot.tree.command(name="join", description="加入誰是臥底遊戲")
async def join(interaction: discord.Interaction):
    cid = interaction.channel_id
    if cid not in games:
        games[cid] = {"players": [], "started": False, "roles": {}, "words": {}}

    game = games[cid]
    if game["started"]:
        await interaction.response.send_message("遊戲已經開始了，請等下一局！", ephemeral=True)
        return

    if interaction.user in game["players"]:
        await interaction.response.send_message("你已經在名單裡囉！", ephemeral=True)
        return

    game["players"].append(interaction.user)
    names = "、".join([p.display_name for p in game["players"]])
    await interaction.response.send_message(
        f"✅ {interaction.user.mention} 已加入！目前人數：{len(game['players'])}\n目前玩家：{names}"
    )


@bot.tree.command(name="start", description="開始誰是臥底（至少需要 3 人）")
async def start(interaction: discord.Interaction):
    cid = interaction.channel_id
    game = games.get(cid)

    if not game or len(game["players"]) < 3:
        await interaction.response.send_message("至少需要 **3 人** 才能開始喔！請大家先輸入 `/join`", ephemeral=True)
        return

    if game["started"]:
        await interaction.response.send_message("遊戲已經在進行中囉！", ephemeral=True)
        return

    game["started"] = True
    civilian_word, undercover_word = random.choice(WORD_PAIRS)

    # 隨機抽 1 位臥底
    undercover = random.choice(game["players"])
    game["undercover"] = undercover

    for p in game["players"]:
        if p.id == undercover.id:
            game["roles"][p.id] = "臥底"
            game["words"][p.id] = undercover_word
        else:
            game["roles"][p.id] = "平民"
            game["words"][p.id] = civilian_word

    view = WordButtonView(cid)
    await interaction.response.send_message(
        f"🎮 **誰是臥底開始！**（共 {len(game['players'])} 人，其中有 **1 位臥底**）\n"
        f"請點擊下方按鈕偷偷查看自己的題目：",
        view=view,
    )


@bot.tree.command(name="reveal", description="公佈答案並結束這一局")
async def reveal(interaction: discord.Interaction):
    cid = interaction.channel_id
    game = games.get(cid)

    if not game or not game["started"]:
        await interaction.response.send_message("目前沒有進行中的遊戲。", ephemeral=True)
        return

    undercover = game["undercover"]
    undercover_word = game["words"][undercover.id]
    civilian_word = next(w for uid, w in game["words"].items() if uid != undercover.id)

    await interaction.response.send_message(
        f"📢 **答案揭曉！**\n"
        f"🕵️ **臥底是**：{undercover.mention}\n"
        f"🟢 平民詞：**{civilian_word}**\n"
        f"🔴 臥底詞：**{undercover_word}**"
    )
    # 清除狀態，方便開下一局
    del games[cid]


@bot.tree.command(name="reset", description="重置目前的遊戲房間")
async def reset(interaction: discord.Interaction):
    cid = interaction.channel_id
    if cid in games:
        del games[cid]
    await interaction.response.send_message("🔄 遊戲已重置，可以重新使用 `/join` 加入。")
##定時提醒part

@tasks.loop(time=REMIND_TIMES1)
async def daily_ritual1():
    channel = bot.get_channel(1487820679738032319) # 記得換成你的頻道 ID
    if channel:
        await channel.send(f"<@&{ROLE_ID1}>叮咚！有人跟我說他有事要做 ٩(｡・ω・｡)و\n我來看看他做的怎樣了")

@tasks.loop(time=REMIND_TIMES2)
async def daily_ritual2():
    channel = bot.get_channel(1487820679738032319) # 記得換成你的頻道 ID
    if channel:
        await channel.send(f"<@&{ROLE_ID2}>嗶嗶嗶！你好阿~現在是休息時間~\n記得喝水吃飯上廁所啊ლ⁠(⁠・⁠﹏⁠・⁠ლ⁠)")

@tasks.loop(time=REMIND_TIMES3)
async def sleep_alarm():
    channel = bot.get_channel(1487820679738032319) # 記得換成你的頻道 ID
    if channel:
        time1 = datetime.now(tw_tz).strftime("%H:%M")
        await channel.send(f"<@&1500387079065047171> \n⏰ 嗡嗡嗡嗡\n現在時間{time1}\n12點睡覺小組洗澡了沒？\n躺在床上了沒？\n誰還在活網？\n糾察隊嗶嗶嗶⁠)")

@tasks.loop(time=ALARM_TIME)
async def scheduled_alarm():
    # 取得今天的星期幾 (0=Mon, 1=Tue, 2=Wed, 3=Thu, 4=Fri, 5=Sat, 6=Sun)
    today = datetime.now(tw_tz).weekday()
    
    # 判斷是否為週一 (0)、週三 (2) 或週五 (4)
    if today in [0, 2, 4]:
        channel = bot.get_channel(1487820679738032319)
        if channel:
            # 轉換數字變成中文方便閱讀
            day_map = {0: "一", 2: "三", 4: "五"}
            day = day_map[today]
            await channel.send(f"🔔 叮叮叮！現在是週{day}晚上10:30，召喚<@&{ROLE_ID_book}>們提醒希姆備考喔(,,・ω・,,)")

# 準備工作：確保機器人連線後才開始計時
@daily_ritual1.before_loop
async def before_daily_ritual1():
    await bot.wait_until_ready()

@daily_ritual2.before_loop
async def before_daily_ritual2():
    await bot.wait_until_ready()

@scheduled_alarm.before_loop
async def before_alarm():
    await bot.wait_until_ready()

##匿名投稿區
ADMIN_CHANNEL_ID =1488105547063492681
PUBLIC_CHANNEL_ID =1487713981903667311
#宇宙許願區
WISH_CHANNEL_TD=1580227390318182560

@bot.event
async def on_message(message):
    # 讓指令功能繼續運作 (這行一定要加，否則音樂指令會失效！)
    await bot.process_commands(message)

    # 如果是頻道 1 的新訊息 (且是投稿格式)
    if message.channel.id == ADMIN_CHANNEL_ID and "📩 **新投稿：**\n" in message.content:
        await message.add_reaction("✅")
        await message.add_reaction("❌")
    
    if message.author == bot.user:
        return
    
    if bot.user.mentioned_in(message) and "早安" in message.content:
        # 準備回話清單
        reply_text = random.choice(MORNING_RESPONSES).format(name=message.author.display_name)
        await message.reply(reply_text)
    
    if bot.user.mentioned_in(message) and "晚安" in message.content:
        # 準備回話清單
        reply_text = random.choice(SLEEP_RESPONSES).format(name=message.author.display_name)
        await message.reply(reply_text)

    if bot.user.mentioned_in(message) and "吃什麼" in message.content:
        # 準備回話清單
        reply_text = random.choice(FOOD_RESPONSES)
        await message.reply(reply_text)
    
    if bot.user.mentioned_in(message) and "運勢" in message.content:
        card_key = random.choice(list(TAROT_RESPONSES.keys()))
        is_upright = random.choice([True, False])
        advise_key = "advise1" if is_upright else "advise2"
        upright= "正位" if is_upright else "逆位"
        # 準備回話清單
    #   reply_text = random.choice(TAROT_RESPONSES).format(name=message.author.display_name)
        reply_text = TAROT_RESPONSES[card_key]["name"]+" "+upright+" "+"\n"+TAROT_RESPONSES[card_key][advise_key].format(name=message.author.display_name)
        await message.reply(reply_text)
    
    if bot.user.mentioned_in(message) and "塔羅牌" in message.content:
        # 準備回話清單
        reply_text = ""
        for i in range(77):
            keys = list(TAROT_RESPONSES.keys())
            reply_text +=keys[i] + " " + TAROT_RESPONSES[keys[i]]["name"] + "\n"
        await message.reply(reply_text)

    if message.channel.id == WISH_CHANNEL_TD:
        reply_text = random.choice(WISH_RESPONSES)
        await message.reply(reply_text)

    if bot.user.mentioned_in(message) and "聖誕節快樂" in message.content:
        reply_text = random.choice(CHRISTMAS_RESPONSES).format(name=message.author.display_name)
        await message.reply(reply_text)

@bot.event
async def on_raw_reaction_add(payload):
    if payload.user_id == bot.user.id: return
    if payload.channel_id != ADMIN_CHANNEL_ID: return
    
    # 取得頻道與訊息物件
    channel1 = bot.get_channel(payload.channel_id)
    try:
        message = await channel1.fetch_message(payload.message_id)
    except: return

    # 判斷點擊的表情
    if str(payload.emoji) == "✅":
        channel2 = bot.get_channel(PUBLIC_CHANNEL_ID)
        # 提取內容並發送 (使用 Embed 比較精緻)
        content = message.content.replace("📩 **新投稿：**\n", "")
        embed = discord.Embed(title="📜 匿名投稿", description=content+"\n\n歡迎各位匿名投稿(´▽`)https://genie2007ouo.pythonanywhere.com/ \n投稿將在人工審核(管理員們)後由胡亓發布在這裡", color=0xD3A4FF)
        await channel2.send(embed=embed)
        await message.delete() # 審核完刪除單子
        
    elif str(payload.emoji) == "❌":
        await message.delete() # 不通過直接刪除

##清訊息(用戶)
@bot.command()
@commands.has_permissions(manage_messages=True) # 確保只有有權限的人能用
async def clean(ctx, member: discord.Member, amount: int = 100):
    
    def is_member(m):
        return m.author == member

    async with ctx.typing():
        # purge 會執行過濾邏輯：只刪除符合 is_member 條件的訊息
        deleted = await ctx.channel.purge(limit=amount, check=is_member)
    
    await ctx.send(f"🧹 已清理 {member.display_name} 在此頻道的 {len(deleted)} 則訊息。", delete_after=5)

# 錯誤處理：如果沒權限的人亂玩指令
@clean.error
async def clean_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("🚫 你沒有「管理訊息」的權限，不能使用這個指令喔！")

##清訊息(全頻)
@bot.command()
@commands.has_permissions(manage_messages=True) # 限制只有管理員能用
async def purge(ctx, amount: int):
    """
    用法：!purge <數量>
    例如：!purge 50 (直接刪除最近的 50 則訊息)
    """
    if amount <= 0:
        return await ctx.send("請輸入大於 0 的數字喔！")
    
    # 為了安全，我們可以設定一個上限（例如一次最多刪 100 則）
    if amount > 100:
        await ctx.send("⚠️ 安全起見，一次最多只能刪除 100 則訊息。正在為你刪除前 100 則...")
        amount = 100

    async with ctx.typing():
        # 直接執行刪除
        deleted = await ctx.channel.purge(limit=amount)
    
    # 發送成功訊息，並在 3 秒後自動刪除，保持頻道乾淨
    await ctx.send(f"🧹 已成功清理 {len(deleted)} 則訊息！", delete_after=3)

# 錯誤處理：如果參數不是數字
@purge.error
async def purge_error(ctx, error):
    if isinstance(error, commands.BadArgument):
        await ctx.send("❌ 請輸入正確的數字，例如：`!purge 20`")
    elif isinstance(error, commands.MissingPermissions):
        await ctx.send("🚫 你沒有權限執行此指令。")

##遊客身分組
# --- 修改處：設定你的身分組 ID ---
ROLE_A_ID = 1479927475965526127  # 目標身分組 (例如：正式成員)
ROLE_B_ID = 1490237881636094065  # 暫時身分組 (例如：未驗證)
ROLE_C_ID = 1500172980980809919 #沒自介身分組
ROLE_D_ID = 1500173550714224801 #有自介身分組
# 1. 自動監聽：身分組變動時觸發
@bot.event
async def on_member_update(before, after):
    role_a = after.guild.get_role(ROLE_A_ID)
    role_b = after.guild.get_role(ROLE_B_ID)
    role_c = after.guild.get_role(ROLE_C_ID)
    role_d = after.guild.get_role(ROLE_D_ID)
    if not role_a or not role_b or not role_c or not role_d:
        return

    # 邏輯：如果新獲得了 A，就移除 B
    if role_a not in before.roles and role_a in after.roles:
        if role_b in after.roles:
            await after.remove_roles(role_b, reason="已獲得 A 身分組，自動移除 B")
            print(f"✅ 已為 {after.display_name} 移除 B 身分組")

    # 邏輯：如果失去了 A，就補回 B (看你是否需要這個後備)
    if role_a in before.roles and role_a not in after.roles:
        if role_b not in after.roles:
            await after.add_roles(role_b, reason="失去 A 身分組，自動補回 B")
            print(f"ℹ️ 已為 {after.display_name} 補回 B 身分組")

    if role_d not in before.roles and role_d in after.roles:
        if role_c in after.roles:
            await after.remove_roles(role_c, reason="已獲得 d 身分組，自動移除 c")
            print(f"✅ 已為 {after.display_name} 移除 c 身分組")        
    
    # 邏輯：如果失去了自介，就補回 C
    if role_d not in before.roles and role_d not in after.roles:
        if role_c not in after.roles:
            await after.add_roles(role_c, reason="失去自介，自動補回 C")
            print(f"ℹ️ 已為 {after.display_name} 補回 C 身分組")

# 2. 手動指令：一鍵校正全伺服器成員
@bot.command()
@commands.has_permissions(manage_roles=True)
async def sync_roles(ctx):
    """加強版：強制讀取成員並校正身分組"""
    role_a = ctx.guild.get_role(ROLE_A_ID)
    role_b = ctx.guild.get_role(ROLE_B_ID)
    role_c = ctx.guild.get_role(ROLE_C_ID)
    role_d = ctx.guild.get_role(ROLE_D_ID)
    
    if not role_a or not role_b or not role_c or not role_d:
        return await ctx.send("❌ 找不到指定的身分組 ID，請確認代碼最上方的 ID 是否正確。")

    await ctx.send("🔍 正在同步成員資料並開始校正，請稍候...")

    async with ctx.typing():
        # 關鍵修正：如果成員清單為空，強制請求下載成員資料
        if not ctx.guild.chunked:
            await ctx.guild.chunk()

        success_count = 0
        fail_count = 0
        
        for member in ctx.guild.members:
            if member.bot: continue # 略過機器人
            
            try:
                # 狀況 1：沒有 A 且沒有 B -> 補上 B
                if role_a not in member.roles and role_b not in member.roles:
                    await member.add_roles(role_b, reason="一鍵校正：補上 B")
                    success_count += 1                
                elif role_c not in member.roles and role_d not in member.roles:
                    await member.add_roles(role_c, reason="一鍵校正：補上 C")
                    success_count += 1
                # 狀況 2：已有 A 卻還有 B -> 移除 B
                elif role_a in member.roles and role_b in member.roles:
                    await member.remove_roles(role_b, reason="一鍵校正：移除多餘 B")
                    success_count += 1
                elif role_c in member.roles and role_d in member.roles:
                    await member.remove_roles(role_c, reason="一鍵校正：移除多餘 C")
                    success_count += 1
            except discord.Forbidden:
                # 如果權限不足（階層不夠高），會跳到這裡
                fail_count += 1
            except Exception as e:
                print(f"處理 {member.display_name} 時發生錯誤: {e}")

    await ctx.send(f"✅ 校正完成！\n- 成功更新：{success_count} 位\n- 失敗（權限不足）：{fail_count} 位")

# 3. 自動監聽：當有新成員加入伺服器時觸發
@bot.event
async def on_member_join(member):
    # 取得 B 身分組物件
    role_b = member.guild.get_role(ROLE_B_ID)
    role_c = member.guild.get_role(ROLE_C_ID)
    if role_b:
        try:
            # 為新成員加上 B 身分組
            await member.add_roles(role_b, reason="新人進群，自動給予初始身分組")
            print(f"🐣 新成員 {member.display_name} 已自動獲得 B 身分組")
            
            # (選填) 也可以順便在審核頻道或歡迎頻道發個通知
            # welcome_channel = bot.get_channel(你的頻道ID)
            # await welcome_channel.send(f"歡迎 {member.mention} 來到伺服器！請記得完成驗證喔～")
            
        except discord.Forbidden:
            print(f"❌ 權限不足！無法為 {member.display_name} 加上身分組。請檢查機器人權限順序。")
        except Exception as e:
            print(f"❌ 發生錯誤：{e}")
    elif role_c:
        try:
            # 為新成員加上 C 身分組
            await member.add_roles(role_c, reason="新人進群，自動給予初始身分組")
            print(f"🐣 新成員 {member.display_name} 已自動獲得 C 身分組")
            
            # (選填) 也可以順便在審核頻道或歡迎頻道發個通知
            # welcome_channel = bot.get_channel(你的頻道ID)
            # await welcome_channel.send(f"歡迎 {member.mention} 來到伺服器！請記得完成驗證喔～")
            
        except discord.Forbidden:
            print(f"❌ 權限不足！無法為 {member.display_name} 加上身分組。請檢查機器人權限順序。")
        except Exception as e:
            print(f"❌ 發生錯誤：{e}")

##定時重啟
@bot.command()
@commands.has_permissions(administrator=True)
async def restart(ctx):
    """手動強制重啟機器人"""
    await ctx.send("🔄 正在執行系統重啟，請稍候...")
    # 關閉所有的 loop 任務
    daily_ritual1.cancel()
    daily_ritual2.cancel()
    scheduled_alarm.cancel()
    sleep_alarm.cancel()
    # 執行重啟
    os.execv(sys.executable, ['python'] + sys.argv)

# 設定重啟時間，建議選在沒人使用的時段，例如凌晨 4 點
REBOOT_TIME = [time(hour=4, minute=0, tzinfo=tw_tz)]

@tasks.loop(time=REBOOT_TIME)
async def auto_reboot():
    print("⏰ 觸發定時重啟任務...")
    # 如果有正在播放音樂，可以先發送通知
    # 執行重啟
    os.execv(sys.executable, ['python'] + sys.argv)

@auto_reboot.before_loop
async def before_reboot():
    await bot.wait_until_ready()

# 記得在 on_ready 啟動它
@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"目前登入身份 --> {bot.user}")
    
    # 檢查任務是否已在執行，避免重複啟動
    tasks_to_start = [auto_reboot, daily_ritual1,daily_ritual2, scheduled_alarm, sleep_alarm]
    for task in tasks_to_start:
        if not task.is_running():
            task.start()

bot.run(TOKEN)