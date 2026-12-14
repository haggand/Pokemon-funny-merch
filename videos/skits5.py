"""Batch 5 skits (Dec 13): more joke skits, same engine as skits.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from skits import skit, SKITS

NEW = {
    'm1': lambda: skit('b5_m1_per_my_last_email', True, 'office', {'A': 'toast', 'B': 'ghost'}, [
        ('A', 'did you get my email?', 'Did you get my email?', 'wide'),
        ('B', 'which one?', 'Which one?', 'cu'),
        ('A', "the one that starts with 'per my last email'.", 'The one that starts with, per my last email.', 'cu'),
        ('B', "...I'm scared.", "I'm scared.", 'cu'),
    ], ['ghost-hoodie', 'toast-tee'], 'office survival fits', 'Office survival fits.', ['Am', 'F', 'C', 'G'], 122, 'ghost'),
    'm2': lambda: skit('b5_m2_dinner_cereal', False, 'kitchen', {'A': 'rock', 'B': 'blorbo'}, [
        ('A', 'what are you making?', 'What are you making?', 'wide'),
        ('B', 'cereal.', 'Cereal.', 'cu'),
        ('A', "it's 7 PM.", "It's seven P M.", 'cu'),
        ('B', 'dinner cereal.', 'Dinner cereal.', 'cu'),
    ], ['nap-tee', 'rock-sweats'], 'chef mode: off', 'Chef mode, off.', ['F', 'C', 'Am', 'G'], 118, 'blorbo', 'GOURMET.', '#f59e0b'),
    'm3': lambda: skit('b5_m3_starting_monday', True, 'living', {'A': 'fish', 'B': 'duck'}, [
        ('A', "I'm starting the gym on monday.", "I'm starting the gym on Monday.", 'wide'),
        ('B', 'which monday?', 'Which Monday?', 'cu'),
        ('A', 'a monday.', 'A Monday.', 'cu'),
        ('B', "that's what you said in march.", "That's what you said in March.", 'cu'),
    ], ['fish-hoodie', 'duck-tee'], 'gym fits. gym optional.', 'Gym fits. Gym optional.', ['Am', 'F', 'C', 'G'], 126, 'fish', 'ANY DAY NOW.', '#a3e635'),
    'm4': lambda: skit('b5_m4_are_you_awake', False, 'bedroom', {'A': 'ghost', 'B': 'blorbo'}, [
        ('A', 'psst. are you awake?', 'Psst. Are you awake?', 'wide'),
        ('B', 'no.', 'No.', 'cu'),
        ('A', 'me neither.', 'Me neither.', 'cu'),
        ('A', '...wanna get snacks?', 'Wanna get snacks?', 'cu'),
        ('B', "I'm putting on shoes.", "I'm putting on shoes.", 'cu'),
    ], ['ghost-sweats', 'nap-hoodie'], 'midnight snack uniform', 'Midnight snack uniform.', ['F', 'C', 'G', 'Am'], 114, 'ghost'),
    'm5': lambda: skit('b5_m5_what_do_you_want', False, 'living', {'A': 'duck', 'B': 'rock'}, [
        ('A', 'what do you want for christmas?', 'What do you want for Christmas?', 'wide'),
        ('B', 'nothing.', 'Nothing.', 'cu'),
        ('A', 'ok, nothing it is!', 'Okay, nothing it is!', 'wide'),
        ('B', '...I WANTED SOMETHING.', 'I wanted something!', 'cu'),
    ], ['rock-tee', 'duck-shorts'], 'gift for the "I want nothing" friend', 'A gift for the I want nothing friend.', ['C', 'Am', 'F', 'G'], 120, 'rock', 'WRONG ANSWER.', '#ef4444'),
    'm6': lambda: skit('b5_m6_group_project', True, 'office', {'A': 'toast', 'B': 'fish'}, [
        ('A', 'so who did what on the group project?', 'So, who did what on the group project?', 'wide'),
        ('B', 'I did a lot of the... thinking.', 'I did a lot of the, thinking.', 'cu'),
        ('A', 'you joined the call once.', 'You joined the call once.', 'cu'),
        ('B', 'and I thought about it.', 'And I thought about it.', 'cu'),
    ], ['toast-sweats', 'fish-hoodie'], 'fits for doing the bare minimum', 'Fits for doing the bare minimum.', ['Am', 'F', 'C', 'G'], 124, 'fish'),
}
SKITS.update(NEW)
