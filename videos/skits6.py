"""Batch 6 (Dec 14): question-chain skits (hook -> payoff -> new question), HUD counter on top."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from skits import skit, SKITS
X = (['nap-tee', 'nap-hoodie'], 'x', 'x', ['F', 'C', 'G', 'Am'], 116)
NEW = {
    'n1': lambda: skit('b6_n1_nap_off', False, 'bedroom', {'A': 'toast', 'B': 'blorbo'}, [
        ('A', 'can blorbo sleep through ANY alarm?', 'Can Blorbo sleep through any alarm?', 'wide', 'NAP CHALLENGE'),
        ('A', 'round 1. alarm clock! BEEP BEEP!', 'Round one. Alarm clock! Beep beep!', 'cu', 'ROUND 1: ALARM CLOCK'),
        ('B', 'zzz...', 'Zzz.', 'cu'),
        ('A', 'round 2. AIR HORN!', 'Round two. Air horn!', 'cu', 'ROUND 2: AIR HORN'),
        ('B', 'zzz... zzz...', 'Zzz. Zzz.', 'cu'),
        ('A', "round 3. ...I'm eating your snacks.", "Round three. I'm eating your snacks.", 'cu', 'ROUND 3: ???'),
        ('B', "I'M UP.", "I'm up!", 'cu'),
    ], ['nap-tee', 'nap-hoodie'], 'x', 'x', ['F', 'C', 'G', 'Am'], 116, 'blorbo', 'SNACKS > SLEEP.', '#a855f7'),
    'n2': lambda: skit('b6_n2_wrap_race', False, 'living', {'A': 'duck', 'B': 'ghost'}, [
        ('A', 'gift wrap race! 3... 2... 1... GO!', 'Gift wrap race! Three, two, one, go!', 'wide', 'GIFT WRAP RACE'),
        ('B', 'done! 10 seconds!', 'Done! Ten seconds!', 'cu', 'GHOSTY: 0:10'),
        ('A', 'done! 8 seconds! I WIN!', 'Done! Eight seconds! I win!', 'cu', 'DUCK: 0:08'),
        ('B', 'wait... where is the present?', 'Wait. Where is the present?', 'cu', 'DUCK: 0:08 ...?'),
        ('A', '...I wrapped myself.', 'I wrapped myself.', 'cu'),
    ], ['duck-tee', 'ghost-hoodie'], 'x', 'x', ['C', 'Am', 'F', 'G'], 120, 'duck', 'SPECIAL DELIVERY.', '#ff4fa3'),
    'n3': lambda: skit('b6_n3_spot_me_2', True, 'gym', {'A': 'fish', 'B': 'rock'}, [
        ('A', 'bro. spot me. one grape.', 'Bro. Spot me. One grape.', 'wide', 'SET 1: 1 GRAPE'),
        ('B', '...fine.', 'Fine.', 'cu'),
        ('A', 'TWO grapes. light weight!', 'Two grapes. Light weight!', 'cu', 'SET 2: 2 GRAPES'),
        ('B', "bro, you're shaking.", "Bro, you're shaking.", 'cu'),
        ('A', 'THREE GRAPES. new record!', 'Three grapes. New record!', 'cu', 'SET 3: 3 GRAPES'),
        ('B', '...the bar just snapped.', 'The bar just snapped.', 'cu'),
    ], ['fish-hoodie', 'rock-sweats'], 'x', 'x', ['Am', 'F', 'C', 'G'], 126, 'fish', 'TOO STRONG.', '#a3e635'),
    'n4': lambda: skit('b6_n4_diet_monday', False, 'kitchen', {'A': 'rock', 'B': 'toast'}, [
        ('A', 'diet starts monday. last cookie.', 'Diet starts Monday. Last cookie.', 'wide', 'THURSDAY'),
        ('A', 'last donut.', 'Last donut.', 'cu', 'FRIDAY'),
        ('B', 'you said LAST cookie.', 'You said last cookie.', 'cu', 'FRIDAY'),
        ('A', "last pizza. it's the weekend.", "Last pizza. It's the weekend.", 'cu', 'SATURDAY'),
        ('B', "it's sunday. what is THAT?", "It's Sunday. What is that?", 'cu', 'SUNDAY'),
        ('A', 'a goodbye cake.', 'A goodbye cake.', 'cu', 'SUNDAY'),
    ], ['rock-tee', 'toast-tee'], 'x', 'x', ['F', 'C', 'Am', 'G'], 118, 'rock', 'MONDAY: CANCELLED.', '#ef4444'),
}
SKITS.update(NEW)

NEW2 = {
    'g1': lambda: skit('b6_g1_downhill', False, 'living', {'A': 'duck', 'B': 'rock'}, [
        ('A', 'so how was your week?', 'So, how was your week?', 'wide'),
        ('B', 'honestly?', 'Honestly?', 'cu'),
        ('B', 'it kind of went... downhill.', 'It kind of went, downhill.', 'cu'),
    ], ['rock-tee', 'duck-tee'], 'x', 'x', ['C', 'Am', 'F', 'G'], 120, 'rock'),
}
SKITS.update(NEW2)
