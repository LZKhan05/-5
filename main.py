# 내전봇/main.py

import discord
from discord.ext import commands
from discord import app_commands
from dotenv import load_dotenv
import os

# 환경 변수 로드
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")


# 봇 설정
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

# 사용자 정보를 임시 저장할 메모리 공간
user_data = {}

# 내전 정보를 스레드 ID별로 저장
match_data = {}

# (테스트용) 스레드 생성 채널 ID – 나중에 교체 가능
THREAD_CHANNEL_ID = 1400930077310451752

# 정보등록
@bot.tree.command(name="정보등록", description="소환사명, 티어, 주라인, 부라인을 등록합니다.")
@app_commands.describe(
    summoner_name="소환사명을 입력하세요.",
    tier="현재 티어를 입력하세요.",
    main_lane="주 라인을 입력하세요.",
    sub_lane="부 라인을 입력하세요."
)
async def register_info(interaction: discord.Interaction, summoner_name: str, tier: str, main_lane: str, sub_lane: str):
    user_id = interaction.user.id
    user_data[user_id] = {
        "디스코드 닉네임": interaction.user.name,
        "소환사명": summoner_name,
        "티어": tier,
        "주라인": main_lane,
        "부라인": sub_lane
    }
    await interaction.response.send_message("✅ 정보 등록이 완료되었습니다!", ephemeral=True)

# 정보수정
@bot.tree.command(name="정보수정", description="기존 등록된 정보를 수정합니다.")
@app_commands.describe(
    summoner_name="소환사명을 입력하세요.",
    tier="현재 티어를 입력하세요.",
    main_lane="주 라인을 입력하세요.",
    sub_lane="부 라인을 입력하세요."
)
async def update_info(interaction: discord.Interaction, summoner_name: str, tier: str, main_lane: str, sub_lane: str):
    user_id = interaction.user.id
    user_data[user_id] = {
        "디스코드 닉네임": interaction.user.name,
        "소환사명": summoner_name,
        "티어": tier,
        "주라인": main_lane,
        "부라인": sub_lane
    }
    await interaction.response.send_message("🔁 정보 수정이 완료되었습니다!", ephemeral=True)

# 정보조회
@bot.tree.command(name="정보조회", description="해당 유저의 등록 정보를 확인합니다.")
@app_commands.describe(user="조회할 유저를 선택하세요.")
async def view_info(interaction: discord.Interaction, user: discord.User):
    user_id = user.id
    if user_id not in user_data:
        await interaction.response.send_message("❌ 해당 유저는 정보 등록을 하지 않았습니다.", ephemeral=True)
        return
    info = user_data[user_id]
    embed = discord.Embed(
        title=f"📘 {info['디스코드 닉네임']}님의 등록 정보",
        color=discord.Color.blue()
    )
    embed.add_field(name="소환사명", value=info["소환사명"], inline=False)
    embed.add_field(name="티어", value=info["티어"], inline=False)
    embed.add_field(name="주라인", value=info["주라인"], inline=False)
    embed.add_field(name="부라인", value=info["부라인"], inline=False)
    await interaction.response.send_message(embed=embed, ephemeral=True)

# 내전생성
@bot.tree.command(name="내전생성", description="내전을 생성하고 스레드를 만듭니다.")
@app_commands.describe(
    date="MMDD 형식의 날짜 (예: 0810)",
    time="HHMM 형식의 시간 (예: 2130)",
    box="진행할 BoX 판 수 (예: 3 → Bo3)",
    title="내전 제목"
)
async def create_match(interaction: discord.Interaction, date: str, time: str, box: int, title: str):
    thread_channel = bot.get_channel(THREAD_CHANNEL_ID)
    if not thread_channel:
        await interaction.response.send_message("❌ 스레드 생성 채널을 찾을 수 없습니다.", ephemeral=True)
        return
    thread_name = f"{date} {time} Bo{box} {title}"
    thread = await thread_channel.create_thread(
        name=thread_name,
        type=discord.ChannelType.public_thread
    )
    await thread.send(f"🧩 주최자: {interaction.user.mention}")
    match_data[thread.id] = {
        "주최자": interaction.user.id,
        "참가자": [interaction.user.id],
        "BoX": box,
        "제목": title,
        "상태": "모집중"
    }
    await interaction.response.send_message(f"✅ 내전이 생성되었습니다: {thread.mention}", ephemeral=True)

# 내전참가
@bot.tree.command(name="내전참가", description="내전에 참가합니다.")
async def join_match(interaction: discord.Interaction):
    thread = interaction.channel
    if not isinstance(thread, discord.Thread):
        await interaction.response.send_message("❌ 이 명령어는 내전 스레드에서만 사용할 수 있습니다.")
        return
    if thread.id not in match_data:
        await interaction.response.send_message("❌ 이 스레드는 내전 정보가 존재하지 않습니다.")
        return
    user_id = interaction.user.id
    match = match_data[thread.id]
    if user_id in match["참가자"]:
        await interaction.response.send_message("⚠️ 이미 내전에 참가하셨습니다.")
        return
    match["참가자"].append(user_id)
    await interaction.response.send_message(f"✅ {interaction.user.name} 님이 내전에 참가하셨습니다.")

# 참가취소
@bot.tree.command(name="참가취소", description="내전 참가를 취소합니다.")
async def cancel_match(interaction: discord.Interaction):
    thread = interaction.channel
    if not isinstance(thread, discord.Thread):
        await interaction.response.send_message("❌ 이 명령어는 내전 스레드에서만 사용할 수 있습니다.")
        return
    if thread.id not in match_data:
        await interaction.response.send_message("❌ 이 스레드는 내전 정보가 존재하지 않습니다.")
        return
    user_id = interaction.user.id
    match = match_data[thread.id]
    if user_id == match["주최자"]:
        await interaction.response.send_message("❌ 주최자는 참가를 취소할 수 없습니다.")
        return
    if user_id not in match["참가자"]:
        await interaction.response.send_message("⚠️ 내전에 참가 중이 아닙니다.")
        return
    match["참가자"].remove(user_id)
    await interaction.response.send_message(f"↩️ {interaction.user.name} 님이 내전 참가를 취소하셨습니다.")

# 참가자
@bot.tree.command(name="참가자", description="내전의 현재 참가자 목록을 확인합니다.")
async def show_participants(interaction: discord.Interaction):
    thread = interaction.channel
    if not isinstance(thread, discord.Thread):
        await interaction.response.send_message("❌ 이 명령어는 내전 스레드에서만 사용할 수 있습니다.", ephemeral=True)
        return
    if thread.id not in match_data:
        await interaction.response.send_message("❌ 이 스레드는 내전 정보가 존재하지 않습니다.", ephemeral=True)
        return
    match = match_data[thread.id]
    participants = match["참가자"]
    if not participants:
        await interaction.response.send_message("🙁 참가자가 없습니다.", ephemeral=True)
        return
    lines = []
    for i, user_id in enumerate(participants, start=1):
        user = await bot.fetch_user(user_id)
        lines.append(f"{i}. {user.name}")
    message = "📋 참가자 목록:\n" + "\n".join(lines)
    await interaction.response.send_message(message, ephemeral=True)

# 내전시작
@bot.tree.command(name="내전시작", description="내전을 시작합니다. (10명 이상 필수)")
async def start_match(interaction: discord.Interaction):
    thread = interaction.channel
    if not isinstance(thread, discord.Thread):
        await interaction.response.send_message("❌ 이 명령어는 내전 스레드에서만 사용할 수 있습니다.")
        return
    if thread.id not in match_data:
        await interaction.response.send_message("❌ 이 스레드는 내전 정보가 존재하지 않습니다.")
        return
    match = match_data[thread.id]
    user_id = interaction.user.id
    if user_id != match["주최자"]:
        await interaction.response.send_message("❌ 주최자만 내전을 시작할 수 있습니다.")
        return
    participants = match["참가자"]
    total = len(participants)
    if total < 10:
        await interaction.response.send_message("❌ 내전은 10명 이상일 때 시작할 수 있습니다.")
        return
    confirmed = participants[:(total // 10) * 10]
    waiting = participants[(total // 10) * 10:]
    confirm_mentions = " ".join(f"<@{uid}>" for uid in confirmed)
    wait_mentions = " ".join(f"<@{uid}>" for uid in waiting)
    match["상태"] = "시작됨"
    match["확정참가자"] = confirmed
    match["대기열"] = waiting
    message = f"🔥 내전이 시작되었습니다!\n{confirm_mentions}"
    if waiting:
        message += f"\n\n🕗 대기열:\n{wait_mentions}"
    await interaction.response.send_message(message)

# 전원알림
@bot.tree.command(name="전원알림", description="내전 참가자들에게 멘션으로 알림을 보냅니다.")
async def notify_all(interaction: discord.Interaction):
    thread = interaction.channel
    if not isinstance(thread, discord.Thread):
        await interaction.response.send_message("❌ 이 명령어는 내전 스레드에서만 사용할 수 있습니다.", ephemeral=True)
        return
    if thread.id not in match_data:
        await interaction.response.send_message("❌ 이 스레드는 내전 정보가 존재하지 않습니다.", ephemeral=True)
        return
    match = match_data[thread.id]
    if interaction.user.id != match["주최자"]:
        await interaction.response.send_message("❌ 주최자만 전원알림을 사용할 수 있습니다.", ephemeral=True)
        return
    if match.get("상태") == "시작됨":
        target_list = match.get("확정참가자", [])
        title = "📣 확정 참가자에게 알림을 보냅니다!"
    else:
        target_list = match.get("참가자", [])
        title = "📣 전원에게 알림을 보냅니다!"
    if not target_list:
        await interaction.response.send_message("🙁 알림을 보낼 대상이 없습니다.", ephemeral=True)
        return
    mentions = " ".join(f"<@{uid}>" for uid in target_list)
    await interaction.response.send_message(f"{title}\n{mentions}")
# 모집취소
@bot.tree.command(name="모집취소", description="내전 시작 전에 주최자가 모집을 취소합니다.")
async def cancel_recruitment(interaction: discord.Interaction):
    thread = interaction.channel
    if not isinstance(thread, discord.Thread):
        await interaction.response.send_message("❌ 이 명령어는 내전 스레드에서만 사용할 수 있습니다.", ephemeral=True)
        return
    if thread.id not in match_data:
        await interaction.response.send_message("❌ 이 스레드는 내전 정보가 존재하지 않습니다.", ephemeral=True)
        return

    match = match_data[thread.id]
    if interaction.user.id != match["주최자"]:
        await interaction.response.send_message("❌ 주최자만 모집을 취소할 수 있습니다.", ephemeral=True)
        return

    if match.get("상태") == "시작됨":
        await interaction.response.send_message("❌ 내전 시작 후에는 모집을 취소할 수 없습니다.", ephemeral=True)
        return

    if len(match["참가자"]) >= 10:
        await interaction.response.send_message("❌ 참가자가 10명 이상이면 모집을 취소할 수 없습니다.", ephemeral=True)
        return

    class ConfirmView(discord.ui.View):
        def __init__(self):
            super().__init__(timeout=30)

        @discord.ui.button(label="예", style=discord.ButtonStyle.danger)
        async def confirm(self, interaction_button: discord.Interaction, button: discord.ui.Button):
            participants = match.get("참가자", [])
            mentions = " ".join(f"<@{uid}>" for uid in participants)
            await thread.send(f"❌ 내전이 취소되었습니다.\n{mentions}")
            await thread.edit(archived=True, locked=True)
            await interaction_button.response.defer()

        @discord.ui.button(label="아니오", style=discord.ButtonStyle.secondary)
        async def cancel(self, interaction_button: discord.Interaction, button: discord.ui.Button):
            await interaction_button.response.send_message("모집 취소를 취소했습니다.", ephemeral=True)

    await interaction.response.send_message(
        "❓ 정말 모집을 취소하시겠습니까?", view=ConfirmView(), ephemeral=True
    )
@bot.tree.command(name="팀장지원", description="내전이 시작된 후 팀장으로 지원합니다.")
async def support_captain(interaction: discord.Interaction):
    thread = interaction.channel

    if not isinstance(thread, discord.Thread):
        await interaction.response.send_message("❌ 이 명령어는 내전 스레드에서만 사용할 수 있습니다.", ephemeral=True)
        return

    if thread.id not in match_data:
        await interaction.response.send_message("❌ 이 스레드는 내전 정보가 존재하지 않습니다.", ephemeral=True)
        return

    match = match_data[thread.id]
    if match.get("상태") != "시작됨":
        await interaction.response.send_message("❌ 내전이 아직 시작되지 않았습니다.", ephemeral=True)
        return

    user_id = interaction.user.id
    if user_id not in match["확정참가자"]:
        await interaction.response.send_message("❌ 내전에 확정된 참가자만 팀장 지원이 가능합니다.", ephemeral=True)
        return

    if "팀장" not in match:
        match["팀장"] = []

    if user_id in match["팀장"]:
        await interaction.response.send_message("⚠️ 이미 팀장으로 지원하셨습니다.", ephemeral=True)
        return

    match["팀장"].append(user_id)
    await interaction.channel.send(f"💡 <@{user_id}> 님이 팀장으로 지원했습니다!")

    # 팀장 인원 확인
    num_players = len(match["확정참가자"])
    required = 2 if num_players == 10 else 4 if num_players == 20 else None

    if required and len(match["팀장"]) == required:
        import random
        random.shuffle(match["팀장"])
        await interaction.channel.send(
            f"✅ 팀장 {required}명이 모두 지원했습니다!\n"
            f"추첨 결과 팀장 순서:\n"
            + "\n".join([f"{i+1}. <@{uid}>" for i, uid in enumerate(match['팀장'])])
        )
@bot.tree.command(name="팀원선택", description="팀장이 팀원을 한 명 선택합니다.")
@app_commands.describe(target="선택할 팀원을 멘션하세요.")
async def pick_member(interaction: discord.Interaction, target: discord.User):
    thread = interaction.channel

    if not isinstance(thread, discord.Thread):
        await interaction.response.send_message("❌ 이 명령어는 내전 스레드에서만 사용할 수 있습니다.", ephemeral=True)
        return

    if thread.id not in match_data:
        await interaction.response.send_message("❌ 이 스레드는 내전 정보가 존재하지 않습니다.", ephemeral=True)
        return

    match = match_data[thread.id]

    if match.get("상태") != "시작됨":
        await interaction.response.send_message("❌ 내전이 시작된 상태에서만 사용할 수 있습니다.", ephemeral=True)
        return

    if interaction.user.id not in match.get("팀장", []):
        await interaction.response.send_message("❌ 팀장만 팀원을 선택할 수 있습니다.", ephemeral=True)
        return

    if target.id not in match["확정참가자"]:
        await interaction.response.send_message("❌ 해당 유저는 내전 참가자가 아닙니다.", ephemeral=True)
        return

    if target.id in match.get("선택된팀원", []):
        await interaction.response.send_message("❌ 이미 선택된 팀원입니다.", ephemeral=True)
        return

    # 스네이크 드래프트 순서 초기화 (팀장 수 상관 없이 자동 생성)
    if "드래프트순서" not in match:
        captains = match["팀장"]
        num_captains = len(captains)
        total_players = len(match["확정참가자"]) - num_captains
        draft_order = []

        forward = list(range(num_captains))
        backward = list(reversed(forward))
        toggle = True

        while len(draft_order) < total_players:
            current_round = forward if toggle else backward
            for idx in current_round:
                if len(draft_order) < total_players:
                    draft_order.append(captains[idx])
            toggle = not toggle

        match["드래프트순서"] = draft_order
        match["선택순서"] = 0
        match["팀배정"] = {cid: [] for cid in captains}
        match["선택된팀원"] = []

    # 현재 차례 확인
    current_turn = match["선택순서"]
    draft_order = match["드래프트순서"]

    if current_turn >= len(draft_order):
        await interaction.response.send_message("⚠️ 모든 팀원 선택이 완료되었습니다.", ephemeral=True)
        return

    expected_captain = draft_order[current_turn]
    if interaction.user.id != expected_captain:
        await interaction.response.send_message("❌ 지금은 당신의 차례가 아닙니다.", ephemeral=True)
        return

    # 선택 처리
    match["팀배정"][interaction.user.id].append(target.id)
    match["선택된팀원"].append(target.id)
    match["선택순서"] += 1

    await interaction.channel.send(
        f"✅ <@{interaction.user.id}> 님이 <@{target.id}> 님을 팀원으로 선택했습니다!"
    )

    # 자동 완료 메시지
    if match["선택순서"] == len(match["드래프트순서"]):
        await interaction.channel.send("🎉 팀원 선택이 모두 완료되었습니다! 이제 `/내팀`이나 `/팀조회`로 확인하세요.")
@bot.tree.command(name="내팀", description="내가 속한 팀의 팀원 목록을 확인합니다.")
async def my_team(interaction: discord.Interaction):
    thread = interaction.channel

    if not isinstance(thread, discord.Thread):
        await interaction.response.send_message("❌ 이 명령어는 내전 스레드에서만 사용할 수 있습니다.", ephemeral=True)
        return

    if thread.id not in match_data:
        await interaction.response.send_message("❌ 이 스레드는 내전 정보가 존재하지 않습니다.", ephemeral=True)
        return

    match = match_data[thread.id]

    if "팀배정" not in match:
        await interaction.response.send_message("❌ 아직 팀이 구성되지 않았습니다.", ephemeral=True)
        return

    user_id = interaction.user.id
    my_team = None
    for captain_id, members in match["팀배정"].items():
        if user_id == captain_id or user_id in members:
            my_team = [captain_id] + members
            break

    if not my_team:
        await interaction.response.send_message("❌ 당신은 어떤 팀에도 속해 있지 않습니다.", ephemeral=True)
        return

    lines = []
    for i, uid in enumerate(my_team, 1):
        user_info = user_data.get(uid)
        if user_info:
            summoner = user_info["소환사명"]
            tier = user_info["티어"]
            lane1 = user_info["주라인"]
            lane2 = user_info["부라인"]
            lines.append(f"{i}. <@{uid}> ({summoner}, {tier}, {lane1}/{lane2})")
        else:
            lines.append(f"{i}. <@{uid}>")

    await interaction.response.send_message("📋 당신의 팀:\n" + "\n".join(lines), ephemeral=True)
@bot.tree.command(name="팀조회", description="번호를 통해 해당 팀의 팀원 목록을 확인합니다.")
@app_commands.describe(team_number="조회할 팀 번호 (1, 2, 3...)")
async def view_team(interaction: discord.Interaction, team_number: int):
    thread = interaction.channel

    if not isinstance(thread, discord.Thread):
        await interaction.response.send_message("❌ 이 명령어는 내전 스레드에서만 사용할 수 있습니다.", ephemeral=True)
        return

    if thread.id not in match_data:
        await interaction.response.send_message("❌ 이 스레드는 내전 정보가 존재하지 않습니다.", ephemeral=True)
        return

    match = match_data[thread.id]

    if "팀배정" not in match or "팀장" not in match:
        await interaction.response.send_message("❌ 아직 팀이 구성되지 않았습니다.", ephemeral=True)
        return

    captains = match["팀장"]
    if team_number < 1 or team_number > len(captains):
        await interaction.response.send_message("❌ 올바른 팀 번호를 입력해주세요.", ephemeral=True)
        return

    captain_id = captains[team_number - 1]
    team_members = [captain_id] + match["팀배정"].get(captain_id, [])

    lines = []
    for i, uid in enumerate(team_members, 1):
        user_info = user_data.get(uid)
        if user_info:
            summoner = user_info["소환사명"]
            tier = user_info["티어"]
            lane1 = user_info["주라인"]
            lane2 = user_info["부라인"]
            lines.append(f"{i}. <@{uid}> ({summoner}, {tier}, {lane1}/{lane2})")
        else:
            lines.append(f"{i}. <@{uid}>")

    await interaction.response.send_message(f"📋 {team_number}번 팀:\n" + "\n".join(lines), ephemeral=True)
@bot.tree.command(name="선수목록", description="아직 선택되지 않은 선수 목록을 확인합니다. (팀장만 사용 가능)")
async def available_players(interaction: discord.Interaction):
    thread = interaction.channel

    if not isinstance(thread, discord.Thread):
        await interaction.response.send_message("❌ 이 명령어는 내전 스레드에서만 사용할 수 있습니다.", ephemeral=True)
        return

    if thread.id not in match_data:
        await interaction.response.send_message("❌ 이 스레드는 내전 정보가 존재하지 않습니다.", ephemeral=True)
        return

    match = match_data[thread.id]

    if match.get("상태") != "시작됨":
        await interaction.response.send_message("❌ 내전이 시작된 상태에서만 사용할 수 있습니다.", ephemeral=True)
        return

    if interaction.user.id not in match.get("팀장", []):
        await interaction.response.send_message("❌ 팀장만 사용할 수 있는 명령어입니다.", ephemeral=True)
        return

    confirmed = set(match.get("확정참가자", []))
    selected = set(match.get("선택된팀원", []))
    captains = set(match.get("팀장", []))

    available = confirmed - selected - captains

    if not available:
        await interaction.response.send_message("🙁 선택 가능한 선수가 없습니다.", ephemeral=True)
        return

    lines = [f"{i+1}. <@{uid}>" for i, uid in enumerate(available)]
    await interaction.response.send_message("📋 선택 가능한 선수 목록:\n" + "\n".join(lines), ephemeral=True)
@bot.tree.command(name="방장양도", description="다른 유저에게 주최자 권한을 양도합니다.")
@app_commands.describe(target="권한을 넘길 유저를 선택하세요.")
async def transfer_host(interaction: discord.Interaction, target: discord.User):
    thread = interaction.channel

    if not isinstance(thread, discord.Thread):
        await interaction.response.send_message("❌ 이 명령어는 내전 스레드에서만 사용할 수 있습니다.", ephemeral=True)
        return
    if thread.id not in match_data:
        await interaction.response.send_message("❌ 이 스레드는 내전 정보가 존재하지 않습니다.", ephemeral=True)
        return

    match = match_data[thread.id]

    if interaction.user.id != match["주최자"]:
        await interaction.response.send_message("❌ 주최자만 이 명령어를 사용할 수 있습니다.", ephemeral=True)
        return

    if match.get("상태") == "시작됨":
        await interaction.response.send_message("❌ 내전 시작 후에는 방장 양도를 할 수 없습니다.", ephemeral=True)
        return

    class ConfirmTransferView(discord.ui.View):
        def __init__(self):
            super().__init__(timeout=60)

        @discord.ui.button(label="예", style=discord.ButtonStyle.success)
        async def confirm(self, button_interaction: discord.Interaction, button: discord.ui.Button):
            match["주최자"] = target.id
            await thread.send(f"📢 <@{target.id}> 님에게 주최자가 양도되었습니다.")
            await button_interaction.response.defer()

        @discord.ui.button(label="아니오", style=discord.ButtonStyle.secondary)
        async def cancel(self, button_interaction: discord.Interaction, button: discord.ui.Button):
            await button_interaction.response.send_message("⛔ 양도가 성사되지 않았습니다.", ephemeral=True)

    # 날짜 시간 포맷
    from datetime import datetime
    now_str = datetime.now().strftime("%m월 %d일 %H:%M")

    try:
        await target.send(
            f"📥 {now_str} 내전의 주최자 권한을 수락하시겠습니까?",
            view=ConfirmTransferView()
        )
        await interaction.response.send_message("✅ 대상 유저에게 양도 요청을 보냈습니다.", ephemeral=True)
    except discord.Forbidden:
        await interaction.response.send_message("❌ 대상 유저에게 DM을 보낼 수 없습니다.", ephemeral=True)
@bot.tree.command(name="추방투표", description="확정 참가자 중 특정 유저에 대한 추방 투표를 시작합니다.")
@app_commands.describe(target="추방할 유저를 지정하세요.")
async def vote_kick(interaction: discord.Interaction, target: discord.User):
    thread = interaction.channel

    if not isinstance(thread, discord.Thread):
        await interaction.response.send_message("❌ 이 명령어는 내전 스레드에서만 사용할 수 있습니다.", ephemeral=True)
        return

    if thread.id not in match_data:
        await interaction.response.send_message("❌ 이 스레드는 내전 정보가 존재하지 않습니다.", ephemeral=True)
        return

    match = match_data[thread.id]

    if interaction.user.id != match["주최자"]:
        await interaction.response.send_message("❌ 주최자만 이 명령어를 사용할 수 있습니다.", ephemeral=True)
        return

    if match.get("상태") != "시작됨":
        await interaction.response.send_message("❌ 내전이 시작된 상태에서만 사용할 수 있습니다.", ephemeral=True)
        return

    if target.id not in match.get("확정참가자", []):
        await interaction.response.send_message("❌ 해당 유저는 확정 참가자가 아닙니다.", ephemeral=True)
        return

    voters = set(match["확정참가자"])
    vote_count = {"찬성": set()}

    class VoteView(discord.ui.View):
        def __init__(self):
            super().__init__(timeout=60)

        @discord.ui.button(label="찬성", style=discord.ButtonStyle.danger)
        async def vote_yes(self, btn_interaction: discord.Interaction, button: discord.ui.Button):
            voter = btn_interaction.user.id
            if voter not in voters:
                await btn_interaction.response.send_message("❌ 당신은 투표 권한이 없습니다.", ephemeral=True)
                return
            if voter in vote_count["찬성"]:
                await btn_interaction.response.send_message("⚠️ 이미 투표하셨습니다.", ephemeral=True)
                return

            vote_count["찬성"].add(voter)
            await btn_interaction.response.send_message("✅ 투표가 기록되었습니다.", ephemeral=True)

            if len(vote_count["찬성"]) >= int(len(voters) * 0.7):
                self.stop()
                match["확정참가자"].remove(target.id)
                await thread.send(f"🗳️ 투표 결과: <@{target.id}> 님이 추방되었습니다.")

                # 대기열 보충
                if match.get("대기열"):
                    replacement = match["대기열"].pop(0)
                    match["확정참가자"].append(replacement)
                    await thread.send(f"🔁 <@{replacement}> 님이 대기열에서 합류했습니다.")

    await interaction.response.send_message(
        f"⚠️ <@{target.id}> 님에 대한 추방 투표가 시작되었습니다. 확정 참가자만 투표할 수 있습니다.",
        view=VoteView()
    )
@bot.tree.command(name="내전종료", description="내전을 종료하고 스레드를 닫습니다. (주최자만 가능)")
async def end_match(interaction: discord.Interaction):
    thread = interaction.channel

    if not isinstance(thread, discord.Thread):
        await interaction.response.send_message("❌ 이 명령어는 내전 스레드에서만 사용할 수 있습니다.", ephemeral=True)
        return

    if thread.id not in match_data:
        await interaction.response.send_message("❌ 이 스레드는 내전 정보가 존재하지 않습니다.", ephemeral=True)
        return

    match = match_data[thread.id]
    if interaction.user.id != match["주최자"]:
        await interaction.response.send_message("❌ 주최자만 내전을 종료할 수 있습니다.", ephemeral=True)
        return

    await thread.send("📴 내전이 종료되었습니다. 스레드를 닫습니다.")
    await thread.edit(archived=True, locked=True)
    del match_data[thread.id]

    await interaction.response.send_message("✅ 내전이 성공적으로 종료되었습니다.", ephemeral=True)
# /링크 명령어 추가
@bot.tree.command(name="링크", description="밴픽/코인토스/사다리타기 바로가기를 출력합니다.")
async def send_links(interaction: discord.Interaction):
    embed = discord.Embed(title="🧭 내전 도구 바로가기", color=0x5865F2)
    embed.add_field(name="밴픽", value="[바로가기](https://www.fearlessdraft.net/)", inline=False)
    embed.add_field(name="코인토스", value="[바로가기](https://erulabo.com/coin-toss)", inline=False)
    embed.add_field(name="사다리타기", value="[바로가기](https://search.naver.com/search.naver?where=nexearch&sm=top_hty&fbm=0&ie=utf8&query=%EC%82%AC%EB%8B%A4%EB%A6%AC%ED%83%80%EA%B8%B0)", inline=False)
    await interaction.response.send_message(embed=embed)
# 봇 준비 완료 시
@bot.event
async def on_ready():
    print(f"봇 로그인 완료: {bot.user}")
    try:
        synced = await bot.tree.sync()
        print(f"슬래시 커맨드 {len(synced)}개 등록됨")
    except Exception as e:
        print(f"명령어 동기화 실패: {e}")

# 디스코드 봇 실행
if __name__ == "__main__":
    bot.run(TOKEN)
