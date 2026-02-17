import random
import time
import sys
import json
import os

# =============================
# GAME BRANDING
# =============================
GAME_TITLE = "ECHOES IN THE DARK — CINEMATIC SURVIVAL HORROR"
CREATOR = "Created by Brian Ossei"
VERSION = "v4.0 — Terminal Horror Immersion"

SAVE_FILE = "save_v4.json"
LEADERBOARD_FILE = "leaderboard_v4.json"

# =============================
# PLAYER TEMPLATE
# =============================
def new_player(name):
    return {
        "name": name,
        "health": 100,
        "sanity": 100,
        "fear": 0,
        "inventory": [],
        "chapter": 1,
        "score": 0,
        "achievements": [],
        "monster_kills": 0,
        "notes": 0,
        "alive": True
    }

# =============================
# UTILITIES
# =============================
def slow(text, speed=0.02):
    for c in text:
        sys.stdout.write(c)
        sys.stdout.flush()
        time.sleep(speed)
    print()

def glitch_text(text):
    glitched = ""
    for c in text:
        if random.random() < 0.05:
            glitched += random.choice(["#", "%", "*", "$", "@"])
        else:
            glitched += c
    return glitched

def beep():
    print("\a", end="")  # terminal beep
    sys.stdout.flush()

def line():
    print("="*60)

# =============================
# SAVE / LOAD
# =============================
def save_game(player):
    with open(SAVE_FILE, "w") as f:
        json.dump(player, f)
    slow("💾 Game Saved.")

def load_game():
    if os.path.exists(SAVE_FILE):
        with open(SAVE_FILE, "r") as f:
            return json.load(f)
    return None

# =============================
# LEADERBOARD
# =============================
def update_leaderboard(player):
    data = []
    if os.path.exists(LEADERBOARD_FILE):
        with open(LEADERBOARD_FILE, "r") as f:
            data = json.load(f)
    data.append({"name": player["name"], "score": player["score"]})
    data = sorted(data, key=lambda x: x["score"], reverse=True)
    with open(LEADERBOARD_FILE, "w") as f:
        json.dump(data[:10], f)

def show_leaderboard():
    if not os.path.exists(LEADERBOARD_FILE):
        slow("No leaderboard yet.")
        return
    with open(LEADERBOARD_FILE, "r") as f:
        data = json.load(f)
    line()
    slow("🏆 TOP SURVIVORS 🏆")
    for i, entry in enumerate(data):
        print(f"{i+1}. {entry['name']} - {entry['score']} pts")
    line()

# =============================
# ACHIEVEMENTS
# =============================
def unlock(player, achievement):
    if achievement not in player["achievements"]:
        player["achievements"].append(achievement)
        slow(f"✨ Achievement Unlocked: {achievement}")
        player["score"] += 50

# =============================
# TERROR EVENTS
# =============================
def terror_event(player):
    event_chance = random.random()
    if event_chance < 0.15:
        slow(glitch_text("👻 Whispers echo through the walls..."))
        beep()
        player["fear"] += 5
        player["sanity"] -= 5
    elif event_chance < 0.25:
        slow(glitch_text("🕯 Shadows flicker in the corner of your vision."))
        player["fear"] += 5
    elif event_chance < 0.30:
        slow(glitch_text("❗ Something brushes past you."))
        beep()
        player["fear"] += 10
        player["sanity"] -= 5

# =============================
# COMBAT
# =============================
def combat(player, difficulty=1):
    slow("\n👹 A creature appears!")
    enemy_health = 20 + 10 * difficulty
    while enemy_health > 0 and player["health"] > 0:
        damage = random.randint(5, 15)
        enemy_health -= damage
        slow(f"You strike for {damage} damage.")
        if enemy_health <= 0:
            slow("You defeated the creature!")
            player["monster_kills"] += 1
            player["score"] += 100
            unlock(player, "Monster Slayer")
            return True
        enemy_damage = random.randint(5, 12)
        player["health"] -= enemy_damage
        slow(f"The creature attacks you for {enemy_damage} damage.")
    if player["health"] <= 0:
        player["alive"] = False
        slow("💀 You were killed by the creature...")
        return False

# =============================
# ROOM EXPLORATION
# =============================
def explore_room(player, room_name, items=None, puzzle=None):
    slow(f"\nYou enter {room_name}.")
    terror_event(player)
    if items and random.random() < 0.6:
        found = random.choice(items)
        slow(f"You found: {found}")
        player["inventory"].append(found)
    if puzzle:
        slow("You notice a puzzle or locked door.")
        answer = input(f"{puzzle['question']} > ")
        if answer.lower() == puzzle['answer'].lower():
            slow("✅ Puzzle solved!")
            player["score"] += 20
        else:
            slow("❌ Puzzle failed! Fear increases.")
            player["fear"] += 10
    if random.random() < 0.4:
        slow("Something moves nearby. Fight or flee!")
        choice = input("1. Fight  2. Flee\n> ")
        if choice == "1":
            combat(player)
        else:
            slow("You flee. Fear spikes!")
            player["fear"] += 10
    slow(f"Health: {player['health']} | Sanity: {player['sanity']} | Fear: {player['fear']}")

# =============================
# HALLUCINATIONS
# =============================
def hallucination(player):
    if player["fear"] > 50 or player["sanity"] < 40:
        slow(glitch_text("👁 Your vision distorts. Whispers grow louder..."))
        beep()
        slow(glitch_text("The walls breathe, the ceiling drips..."))
        player["sanity"] -= 5

# =============================
# CHAPTERS (15+)
# =============================
def chapter_one(player):
    player["chapter"] = 1
    line()
    slow("🌑 CHAPTER 1 — The Message at 2:13 AM 🌑")
    slow("Your phone vibrates. Unknown Number: 'Come to Block C.'")
    explore_room(player, "Campus Lobby", items=["flashlight"])
    explore_room(player, "Storage Room", items=["knife"], puzzle={"question":"Enter 3-digit code","answer":"213"})
    explore_room(player, "Hallway")
    hallucination(player)
    chapter_two(player)

def chapter_two(player):
    player["chapter"] = 2
    line()
    slow("📼 CHAPTER 2 — The Recording 📼")
    slow("A projector turns on by itself. A video plays showing a shadowy figure.")
    explore_room(player, "Observation Room", items=["journal"])
    hallucination(player)
    chapter_three(player)

def chapter_three(player):
    player["chapter"] = 3
    line()
    slow("🔊 CHAPTER 3 — The Lab 🔊")
    explore_room(player, "Main Lab", items=["keycard"])
    explore_room(player, "Secret Storage", puzzle={"question":"Hidden color?","answer":"red"})
    hallucination(player)
    chapter_four(player)

def chapter_four(player):
    player["chapter"] = 4
    line()
    slow("👁 CHAPTER 4 — First Encounter 👁")
    explore_room(player, "Hallway 1")
    combat(player, difficulty=2)
    hallucination(player)
    chapter_five(player)

def chapter_five(player):
    player["chapter"] = 5
    line()
    slow("📂 CHAPTER 5 — The Archives 📂")
    explore_room(player, "Archive Room", items=["old note"])
    hallucination(player)
    chapter_six(player)

def chapter_six(player):
    player["chapter"] = 6
    line()
    slow("🪞 CHAPTER 6 — Mirror Hall 🪞")
    explore_room(player, "Mirror Hall")
    player["sanity"] -= 10
    hallucination(player)
    chapter_seven(player)

def chapter_seven(player):
    player["chapter"] = 7
    line()
    slow("⚗️ CHAPTER 7 — Central Lab ⚗️")
    explore_room(player, "Central Lab", items=["experimental serum"])
    hallucination(player)
    chapter_eight(player)

def chapter_eight(player):
    player["chapter"] = 8
    line()
    slow("🌌 CHAPTER 8 — The Entity 🌌")
    choice = input("\n1. Accept entity\n2. Reject\n> ")
    if choice == "1":
        player["fear"] -= 5
    else:
        player["fear"] += 10
        player["sanity"] -= 15
    hallucination(player)
    chapter_nine(player)

def chapter_nine(player):
    player["chapter"] = 9
    line()
    slow("💥 CHAPTER 9 — Reality Collapses 💥")
    explore_room(player, "Fractured Hallway")
    player["sanity"] -= 10
    hallucination(player)
    chapter_ten(player)

def chapter_ten(player):
    player["chapter"] = 10
    line()
    slow("🏁 CHAPTER 10 — Endings 🏁")
    # Multiple endings based on fear, sanity, inventory, monsters
    if player["fear"] > 80:
        slow("💀 MADNESS ENDING — Your mind fractures; shadows consume you.")
        unlock(player, "Ultimate Madness")
    elif player["sanity"] <= 0:
        slow("👁 CORRUPTION ENDING — You become part of the entity.")
        unlock(player, "Entity Merge")
    elif player["monster_kills"] >= 3 and player["notes"] >= 2:
        slow("🔮 TRUE ENDING — You uncover the entity is a manifestation of your fear.")
        unlock(player, "True Vision")
    else:
        slow("🏃 SURVIVOR ENDING — You escape, but the campus haunts your dreams.")
        unlock(player, "Survivor")
    player["score"] += player["health"] + player["sanity"]
    update_leaderboard(player)
    show_leaderboard()
    slow("Thanks for playing!")
    exit()

# =============================
# MAIN MENU
# =============================
def main():
    line()
    slow(GAME_TITLE)
    slow(CREATOR)
    slow(VERSION)
    line()
    slow("1. New Game")
    slow("2. Load Game")
    slow("3. Leaderboard")
    slow("4. Exit")

    choice = input("> ")
    if choice == "1":
        name = input("Enter your name: ")
        player = new_player(name)
        slow(f"\nWelcome, {player['name']}...\n")
        chapter_one(player)
    elif choice == "2":
        player = load_game()
        if player:
            slow(f"\nWelcome back, {player['name']}...\n")
            chapters = {
                1: chapter_one, 2: chapter_two, 3: chapter_three,
                4: chapter_four, 5: chapter_five, 6: chapter_six,
                7: chapter_seven, 8: chapter_eight, 9: chapter_nine,
                10: chapter_ten
            }
            chapters.get(player["chapter"], chapter_one)(player)
        else:
            slow("No save found.")
            main()
    elif choice == "3":
        show_leaderboard()
        main()
    elif choice == "4":
        slow("Exiting...")
        exit()
    else:
        main()

main()
