"""Batch 7 (Dec 15): hot-take debate skits (silly, divisive, brand-safe)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from skits import skit, SKITS
NEW = {
    'h1': lambda: skit('b7_h1_cereal_soup', False, 'kitchen', {'A': 'duck', 'B': 'toast'}, [
        ('A', 'cereal is soup.', 'Cereal is soup.', 'wide', 'HOT TAKE'),
        ('B', 'excuse me?', 'Excuse me?', 'cu'),
        ('A', "it's a liquid... with stuff in it.", "It's a liquid, with stuff in it.", 'cu'),
        ('B', 'so milk is a smoothie?', 'So milk is a smoothie?', 'cu'),
        ('A', "...don't change the subject.", "Don't change the subject.", 'cu'),
    ], ['duck-tee', 'toast-tee'], 'x', 'x', ['C', 'Am', 'F', 'G'], 120, 'duck', 'SOUP?!', '#f59e0b'),
    'h2': lambda: skit('b7_h2_pineapple_pizza', False, 'kitchen', {'A': 'fish', 'B': 'rock'}, [
        ('A', 'pineapple on pizza is the BEST pizza.', 'Pineapple on pizza is the best pizza.', 'wide', 'HOT TAKE'),
        ('B', 'get out.', 'Get out.', 'cu'),
        ('A', "it's sweet AND salty!", "It's sweet and salty!", 'cu'),
        ('B', 'get. out.', 'Get. Out.', 'cu'),
        ('A', '...can I take the pizza?', 'Can I take the pizza?', 'cu'),
        ('B', '...leave the pizza.', 'Leave the pizza.', 'cu'),
    ], ['fish-hoodie', 'rock-tee'], 'x', 'x', ['F', 'C', 'Am', 'G'], 118, 'rock', 'TRAITOR.', '#ef4444'),
    'h3': lambda: skit('b7_h3_shower_time', False, 'bedroom', {'A': 'ghost', 'B': 'blorbo'}, [
        ('A', 'wait. you shower in the MORNING?', 'Wait. You shower in the morning?', 'wide', 'HOT TAKE'),
        ('B', 'you go to bed DIRTY?', 'You go to bed dirty?', 'cu'),
        ('A', 'I go to bed CLEAN.', 'I go to bed clean.', 'cu'),
        ('B', 'so you wake up... used.', 'So you wake up, used.', 'cu'),
        ('A', '...USED?!', 'Used?!', 'cu'),
    ], ['ghost-hoodie', 'nap-tee'], 'x', 'x', ['F', 'C', 'G', 'Am'], 116, 'ghost', 'FRIENDSHIP OVER.', '#a855f7'),
    'h4': lambda: skit('b7_h4_hotdog_sandwich', False, 'living', {'A': 'duck', 'B': 'rock'}, [
        ('A', 'a hot dog is a sandwich.', 'A hot dog is a sandwich.', 'wide', 'HOT TAKE'),
        ('B', 'no.', 'No.', 'cu'),
        ('A', 'bread. meat. bread.', 'Bread. Meat. Bread.', 'cu'),
        ('B', "it's ONE bread.", "It's one bread.", 'cu'),
        ('A', '...so a taco is a sandwich too.', 'So a taco is a sandwich too.', 'cu'),
        ('B', "I'm leaving.", "I'm leaving.", 'cu'),
    ], ['duck-tee', 'rock-sweats'], 'x', 'x', ['C', 'Am', 'F', 'G'], 120, 'rock', 'CASE CLOSED.', '#16a34a'),
}
SKITS.update(NEW)

NEW2 = {
    'h5': lambda: skit('b7_h5_in_my_house', False, 'bedroom', {'A': 'toast', 'B': 'blorbo'}, [
        ('CARD', 'in my critter house...', None, None),
        ('A', 'everybody wakes up early...', 'Everybody wakes up early.', 'wide', 'IN MY CRITTER HOUSE'),
        ('A', 'everybody makes their bed...', 'Everybody makes their bed.', 'cu', 'IN MY CRITTER HOUSE'),
        ('A', 'everybody goes to the gym...', 'Everybody goes to the gym.', 'cu', 'IN MY CRITTER HOUSE'),
        ('A', 'except blorbo.', 'Except Blorbo.', 'cu', '...EXCEPT BLORBO'),
        ('B', "I'm doing a sleep workout.", "I'm doing a sleep workout.", 'cu', '...EXCEPT BLORBO'),
    ], ['nap-tee', 'nap-hoodie'], 'x', 'x', ['F', 'C', 'G', 'Am'], 116, 'blorbo', 'BUILT DIFFERENT.', '#a855f7'),
}
SKITS.update(NEW2)
