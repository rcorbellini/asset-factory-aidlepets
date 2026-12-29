import json, sys; sys.path[:0] = ['.', 'chf']
from refaz1 import pose
P = {
 'grifo-e': pose('grifo', "flying, at the bottom of a wing beat: both great indigo wings are swept down at the same time, one in front of the body and one behind it, with the wing tips pointing to the ground, lower than the paws, and no wing above the back. The body is stretched and the four golden legs hang loose in the air. It has only two wings"),
 'escorpiao-c': pose('escorpiao', "striking with its tail: the whole long segmented tail is whipped forward over its head and stretched out to the right, almost straight and nearly horizontal, and the green bulb with the black sting is at the far right, low, in front of the pincers, stabbing the ground. The space above its back is empty. Both pincers are wide open"),
 'escorpiao-c2': pose('escorpiao', "attacking fiercely: it lunges forward, the front of the body low, both big pincers wide open and stretched forward to the right, and its huge tail arches high over the body with the green bulb and the black sting coming down in front of its face, pointing at the ground on the right side"),
 'escorpiao-b': pose('escorpiao', "threatening, ready to strike: both big pincers raised high and wide open like two arms, the front of the body lifted from the ground, the huge tail pulled back and up as high as possible with the green bulb and the black sting above the crown"),
}
json.dump(P, open(sys.argv[1], 'w'), indent=1); print(len(P))
