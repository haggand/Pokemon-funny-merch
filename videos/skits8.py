"""Batch 8 (Dec 19): more hot-take debate skits (silly, divisive, brand-safe)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from skits import skit, SKITS
NEW = {
    'h6': lambda: skit('b8_h6_water_wet', False, 'living', {'A': 'fish', 'B': 'duck'}, [
        ('A', "water isn't wet.", "Water isn't wet.", 'wide', 'HOT TAKE'),
        ('B', 'you LIVE in water.', 'You live in water.', 'cu'),
        ('A', 'and I have never been wet.', 'And I have never been wet.', 'cu'),
        ('B', "...you're dripping right now.", "You're dripping right now.", 'cu'),
        ('A', "that's sweat. from arguing.", "That's sweat. From arguing.", 'cu'),
    ], ['fish-hoodie', 'duck-tee'], 'x', 'x', ['C', 'Am', 'F', 'G'], 120, 'fish', 'NOT WET.', '#0ea5e9'),
    'h7': lambda: skit('b8_h7_ketchup_fridge', False, 'kitchen', {'A': 'toast', 'B': 'rock'}, [
        ('A', 'ketchup goes in the CUPBOARD.', 'Ketchup goes in the cupboard.', 'wide', 'HOT TAKE'),
        ('B', 'it goes in the fridge.', 'It goes in the fridge.', 'cu'),
        ('A', 'restaurants leave it on the table!', 'Restaurants leave it on the table!', 'cu'),
        ('B', 'restaurants use it in one day.', 'Restaurants use it in one day.', 'cu'),
        ('A', "...ours is from last year.", "Ours is from last year.", 'cu'),
        ('B', 'FRIDGE. NOW.', 'Fridge. Now.', 'cu'),
    ], ['toast-tee', 'rock-tee'], 'x', 'x', ['F', 'C', 'Am', 'G'], 118, 'rock', 'FRIDGE.', '#ef4444'),
    'h8': lambda: skit('b8_h8_socks_in_bed', False, 'bedroom', {'A': 'ghost', 'B': 'blorbo'}, [
        ('A', 'wait. you sleep in SOCKS?', 'Wait. You sleep in socks?', 'wide', 'HOT TAKE'),
        ('B', 'cold feet are a crime.', 'Cold feet are a crime.', 'cu'),
        ('A', 'your feet need to breathe!', 'Your feet need to breathe!', 'cu'),
        ('B', "they don't. they're asleep.", "They don't. They're asleep.", 'cu'),
        ('A', "...you don't even HAVE feet.", "You don't even have feet.", 'cu'),
    ], ['ghost-hoodie', 'nap-tee'], 'x', 'x', ['F', 'C', 'G', 'Am'], 116, 'blorbo', 'SOCKS ON.', '#a855f7'),
    'h9': lambda: skit('b8_h9_cold_pizza', False, 'kitchen', {'A': 'duck', 'B': 'toast'}, [
        ('A', 'cold pizza beats hot pizza.', 'Cold pizza beats hot pizza.', 'wide', 'HOT TAKE'),
        ('B', "you're a monster.", "You're a monster.", 'cu'),
        ('A', 'no waiting. no burnt mouth.', 'No waiting. No burnt mouth.', 'cu'),
        ('B', '...okay that is kind of smart.', 'Okay, that is kind of smart.', 'cu'),
        ('A', 'and it counts as breakfast.', 'And it counts as breakfast.', 'cu'),
        ('B', 'I hate that you are right.', 'I hate that you are right.', 'cu'),
    ], ['duck-tee', 'toast-tee'], 'x', 'x', ['C', 'Am', 'F', 'G'], 120, 'duck', 'CONVINCED.', '#f59e0b'),
}
SKITS.update(NEW)
