import random
import os
import streamlit as st
from dotenv import load_dotenv
from google import genai

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api_key) if api_key else None

MODEL_NAME = "gemini-3.5-flash-lite"

##### FUNCTIONS #####

if "game_started" not in st.session_state:
    st.session_state.game_started = False

def start_game(name):
     st.session_state.game_started = True
     st.session_state.player_name = name
     st.session_state.approval = 0
     st.session_state.max_approval = 100
     st.session_state.min_approval = -100
     st.session_state.popularity = 0
     st.session_state.max_popularity = 100
     st.session_state.min_popularity = -100
     st.session_state.reputation = 0
     st.session_state.max_reputation = 100
     st.session_state.min_reputation = -100
     st.session_state.inventory =[]
     st.session_state.events = ["home", "initial_performance", "dinner_party", "staff_party", "charity_event", "ball", "last_meeting"]
     st.session_state.event_number = 0
     st.session_state.result_type = ""
     st.session_state.result_message = ""
     st.session_state.result_value = ""
     st.session_state.action_complete = False

def restart_game():
     st.session_state.clear()
     st.rerun()

def get_current_event():
     return st.session_state.events[st.session_state.event_number]

def continue_game():
    st.session_state.result_type = ""
    st.session_state.result_message = ""
    st.session_state.result_value = ""
    st.session_state.action_complete = False
    st.session_state.room_number += 1
    st.rerun()

def reputation():
     if -100 <= st.session_state.reputation < -75:
          return "evil"
     elif -75 <= st.session_state.reputation < -50:
          return "nasty"
     elif -50 <= st.session_state.reputation < -25:
          return "unpleasant"
     elif -25 <= st.session_state.reputation < 0:
          return "mildly annoying"
     elif st.session_state.reputation == 0:
          return "fine"
     elif 0 < st.session_state.reputation < 25:
          return "somewhat nice"
     elif 25 <= st.session_state.reputation < 50:
          return "pleasant"
     elif 50 <= st.session_state.reputation < 75:
          return "lovely"
     elif 75 <= st.session_state.reputation < 100:
          return "a sweetheart"

def approval():
     if -100 <= st.session_state.approval < -75:
          return "a nightmare"
     elif -75 <= st.session_state.approval < -50:
          return "almost uncontrollable"
     elif -50 <= st.session_state.approval < -25:
          return "difficult"
     elif -25 <= st.session_state.approval < 0:
          return "a little rebellious"
     elif st.session_state.approval == 0:
          return "acceptable"
     elif 0 < st.session_state.approval < 25:
          return "well-behaved"
     elif 25 <= st.session_state.approval < 50:
          return "a positive presence"
     elif 50 <= st.session_state.approval < 75:
          return "wonderfully graceful"
     elif 75 <= st.session_state.approval < 100:
          return "perfect"

def popularity():
     if -100 <= st.session_state.popularity < -75:
          return "insufferable"
     elif -75 <= st.session_state.popularity < -50:
          return "awful"
     elif -50 <= st.session_state.popularity < -25:
          return "wince-worthy"
     elif -25 <= st.session_state.popularity < 0:
          return "poor"
     elif st.session_state.popularity == 0:
          return "acceptable"
     elif 0 < st.session_state.popularity < 25:
          return "decent"
     elif 25 <= st.session_state.popularity < 50:
          return "quite enjoyable"
     elif 50 <= st.session_state.popularity < 75:
          return "moving"
     elif 75 <= st.session_state.popularity < 100:
          return "needed as water"

def generate_story(event, action, outcome, fallback_message):
    if client is None:
         return fallback_message

    inventory_text = ", ". join(st.session_state.inventory)
    
    prompt = f"""

  You are the storyteller for a somewhat macabre choice-based survival game called 'The Songbird Project'. The aim of the game is for the player to stay alive and keep their family alive by performing for a cruel, powerful man. If the player maintains a good reputation, is popular amongst the man's social circle, and can keep the man's approval, they may be alright.
 
    Player: {st.session_state.player_name}
    Event: {event}
    Approval: {st.session_state.approval} Points
    Popularity: {st.session_state.popularity} Points
    Reputation: {st.session_state.reputation} Points
    Inventory: {inventory_text}
 
    Action:
    {action}
 
    Outcome:
    {outcome}

    Describe what happens in 30-50 words.
 
    Use second person.
    Use macabre, mildly creepy language.
    Do not change the outcome.
    Do not change health or inventory.
    Do not introduce new choices.
    """
    try:
        interaction = client.interactions.create(
            model="gemini-3.5-flash-lite",
            input=prompt,
            generation_config={"thinking_level": "minimal"}
        )
        if interaction.output_text:
            return interaction.output_text
        return fallback_message
    except Exception as error:
        st.error(f"Gemini error: {error}")
        return fallback_message

def add_item(item):
    if item not in st.session_state.inventory:
                    st.session_state.inventory.append(item)

def has_item(item):
     return item in st.session_state.inventory

def remove_item(item):
     if item in st.session_state.inventory:
          st.session_state.inventory.remove(item)

def worsen_perception(scale, amount):
    if scale == "reputation":
         st.session_state.reputation = st.session_state.reputation - amount
         if st.session_state.reputation < -100:
              st.session_state.reputation = -100
    
    elif scale == "popularity":
         st.session_state.popularity = st.session_state.popularity - amount
         if st.session_state.popularity < -100:
              st.session_state.popularity = -100
    
    elif scale == "approval":
        st.session_state.approval = st.session_state.approval - amount
        if st.session_state.approval < -100:
            st.session_state.approval = -100

def improve_perception(scale, amount):
    if scale == "reputation":
         st.session_state.reputation = st.session_state.reputation + amount
         if st.session_state.reputation > 100:
              st.session_state.reputation = 100

    elif scale == "popularity":
         st.session_state.popularity = st.session_state.popularity + amount
         if st.session_state.popularity > 100:
              st.session_state.popularity = 100

    elif scale == "approval":
         st.session_state.approval = st.session_state.approval + amount
         if st.session_state.approval > 100:
              st.session_state.approval = 100

def roll_dice():
     return random.randint(1,6)

def show_room(title, description):
     """Display a room heading and its description."""
     st.header(title)
     st.write(description)

def show_player_info():
     st.subheader(f" {st.session_state.player_name}")
     left, right = st.columns(2)
     with left:
          st.write(f"Approval: He sees you as {approval()}.")
          st.write(f"Popularity: Your performances are seen as {popularity()}.")
          st.write(f"Reputation: As a person, you are seen as {reputation()}.")
     with right:
          st.write(f"Inventory: {', '.join(st.session_state.inventory)}")
     st.caption(f"Event {st.session_state.event_number + 1}" f"of {len(st.session_state.events)}") 
     st.divider()

def set_result(result_type, message, value="Apple"):
     st.session_state.result_type = result_type
     st.session_state.result_message = message
     st.session_state.result_value = value
     st.session_state.action_complete = True
     st.rerun()

def show_continue_button(text = "Continue"):
     if st.button(text):
        continue_game()


##### Starting Screen #####


if not st.session_state.game_started:
     st.write("You wake at home with a foreboding sense of nervousness. Maybe it will fade.")
     name = st.text_input("What is your name, oh paranoid one?")

     if st.button("Begin the Day"):
          if name.strip():
               start_game(name)
               st.rerun()
          else:
               st.warning("Enter your name first before starting.")
else:
     show_player_info()
     room = get_current_event()