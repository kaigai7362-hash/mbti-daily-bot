import discord
import os
import random
import datetime
from discord.ext import commands
from discord.ui import Button, View, Select
from keep_alive import keep_alive

# Renderの環境変数からトークンを受け取る
TOKEN = os.getenv("DISCORD_TOKEN")

# ボットの設定
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

@bot.event
async def on_ready():
    print(f'{bot.user} が起動しました！')
    try:
        await bot.tree.sync()
    except Exception as e:
        print(e)

# --- データ設定エリア ---
MBTI_TYPES = [
    "ISTJ", "ISFJ", "INFJ", "INTJ", "ISTP", "ISFP", "INFP", "INTP",
    "ESTP", "ESFP", "ENFP", "ENTP", "ESTJ", "ESFJ", "ENFJ", "ENTJ"
]

# 今日のミッション（タイプごとのアドバイス）
MISSIONS = {
    "I": ["今日は1人の時間を大切に。", "好きな音楽を聴いてリラックス。", "無理な付き合いは断ってOK！"],
    "E": ["誰かに自分から挨拶しよう。", "友人をランチに誘ってみて。", "新しいコミュニティを覗いてみよう。"],
    "N": ["空想にふける時間を5分作ろう。", "未来の計画を立ててみて。", "本や映画からインスピレーションを得よう。"],
    "S": ["美味しいおやつを食べよう。", "部屋の換気をして気分転換。", "五感を満たす入浴剤を使ってみて。"],
    "T": ["タスクリストを整理しよう。", "感情論より事実を重視してみて。", "新しい知識を1つ学ぼう。"],
    "F": ["誰かに「ありがとう」を伝えよう。", "自分の気持ちを日記に書いてみて。", "推しの画像を眺めて癒やされよう。"],
    "J": ["予定通りに行動できたら自分を褒めて。", "部屋の片隅を整理整頓。", "早寝早起きを意識してみよう。"],
    "P": ["寄り道を楽しんでみよう。", "計画変更をポジティブに捉えて。", "直感に従って行動してみて！"]
}

LUCKY_COLORS = ["レッド", "ブルー", "グリーン", "イエロー", "パープル", "ピンク", "オレンジ", "ブラック", "ホワイト", "ゴールド"]

# --- 機能1: 毎日の運勢 (/daily) ---
class MBTISelect(Select):
    def __init__(self):
        options = [discord.SelectOption(label=t) for t in MBTI_TYPES]
        super().__init__(placeholder="あなたのタイプを選んでください", min_values=1, max_values=1, options=options)

    async def callback(self, interaction: discord.Interaction):
        user_type = self.values[0]
        
        # 日付とユーザーIDで乱数を固定（1日1回同じ結果になる仕組み）
        today = datetime.date.today().strftime("%Y%m%d")
        seed_val = f"{today}-{interaction.user.id}"
        random.seed(seed_val)

        stars = "⭐" * random.randint(1, 5)
        lucky_partner = random.choice(MBTI_TYPES)
        lucky_color = random.choice(LUCKY_COLORS)
        mission = random.choice(MISSIONS.get(random.choice(list(user_type)), ["今日はゆっくり休もう！"]))

        embed = discord.Embed(title=f"📅 {today} の運勢：{user_type}", color=discord.Color.gold())
        embed.add_field(name="総合運", value=stars, inline=True)
        embed.add_field(name="今日の相棒", value=lucky_partner, inline=True)
        embed.add_field(name="ラッキーカラー", value=lucky_color, inline=True)
        embed.add_field(name="💡 今日のミッション", value=mission, inline=False)
        embed.set_footer(text="毎日0時に更新されます")

        await interaction.response.send_message(embed=embed)

@bot.tree.command(name="daily", description="今日の運勢とミッションを占います")
async def daily(interaction: discord.Interaction):
    view = View()
    view.add_item(MBTISelect())
    await interaction.response.send_message("あなたのタイプを選んでね！", view=view, ephemeral=True)

# --- 機能2: 簡易診断 (/check) ---
QUESTIONS = [
    {"q": "休日は？", "opts": [("みんなと外出", "E"), ("家でゆっくり", "I")]},
    {"q": "考え方は？", "opts": [("現実的", "S"), ("理想的", "N")]},
    {"q": "判断基準は？", "opts": [("論理", "T"), ("感情", "F")]},
    {"q": "計画性は？", "opts": [("きっちり", "J"), ("柔軟に", "P")]}
]

class DiagnosisView(View):
    def __init__(self, step=0, result=""):
        super().__init__()
        self.step = step
        self.result = result
        q = QUESTIONS[step]
        for label, val in q["opts"]:
            btn = Button(label=label, style=discord.ButtonStyle.primary)
            btn.callback = self.create_callback(val)
            self.add_item(btn)

    def create_callback(self, val):
        async def callback(interaction: discord.Interaction):
            new_res = self.result + val
            if self.step + 1 < 4:
                await interaction.response.edit_message(embed=discord.Embed(title=QUESTIONS[self.step+1]["q"], color=discord.Color.green()), view=DiagnosisView(self.step+1, new_res))
            else:
                await interaction.response.edit_message(embed=discord.Embed(title="診断結果", description=f"あなたは **{new_res}** です！\n`/daily` で今日の運勢を見てみよう！", color=discord.Color.gold()), view=None)
        return callback

@bot.tree.command(name="check", description="MBTI簡易診断を行います")
async def check(interaction: discord.Interaction):
    await interaction.response.send_message(embed=discord.Embed(title=QUESTIONS[0]["q"], color=discord.Color.green()), view=DiagnosisView())

keep_alive()
if TOKEN:
    bot.run(TOKEN)