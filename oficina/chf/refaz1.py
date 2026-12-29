import json, sys; sys.path[:0] = ['.', 'chf']
from chf.poses import EST, FIM
from chf.fichas import QUEM
def pose(k, t, refs=None, img='image 1'):
    return dict(cru=1, w=672, h=576, n=8, refs=refs or [f'chf/ref/{k}.png'], p=f"The same {QUEM[k]} of {img}, {EST}, exactly the same creature with the same face, the same proportions and the same size, facing right, now in a new pose: {t}. The whole creature is visible with empty space around it." + FIM)
P = {
 'grifo-d': pose('grifo', "exhausted, lying down on its belly on the ground with its four legs folded, its neck low, its head resting on its front paws with the eyes closed, both great indigo wings fallen open and flat on the ground. The head is still the white cream eagle head of image 1 with its yellow hooked beak and its feathers. It is not a lion head, it has no mane, no muzzle and no lion face"),
 'avetrovao-e': pose('avetrovao', "flying, at the bottom of a wing beat: both wings are swept down at the same time, one on each side of the body, with the two wing tips pointing to the ground, lower than its feet. The body is a little higher and the golden feet are tucked under it. It has only two wings and no wing is raised"),
 'avetrovao-e2': pose('avetrovao', "flying high and proud, in the middle of a wing beat with both wings pushing the air down, the head raised, the eyes open, the beak closed, the golden feet hanging off the ground. It has only two wings", ['r110/avetrovao-d_4.png']),
 'avetrovao-b': pose('avetrovao', "getting ready to strike: the chest pushed out, the head thrown back looking up at the sky with the beak wide open screaming, both wings raised as high as possible and spread wide, the golden feet hanging. There is no lightning, no sparks, no glow and nothing else in the picture"),
 'ent-e': pose('ent', "walking slowly: one of its thick front roots is lifted off the ground and curls forward to the right to take a step, the trunk leans back a little, and the thin dry branch it uses as a walking stick is planted farther to the right. It has only roots: no legs, no feet, no human hands"),
 'mamute-b': pose('mamute', "rearing up like a rearing horse just before it falls: the heavy round body tilted diagonally, the two thick hind legs carry all the weight on the ground, the two thick front legs are folded and hang in the air under its chest, the trunk raised above its head, the long tusks pointing up. It is a four legged animal: it does not stand upright like a bear, it has no arms and no hands. No snow and no white dots"),
}
if __name__ == '__main__':
    json.dump(P, open(sys.argv[1], 'w'), indent=1); print(len(P))
