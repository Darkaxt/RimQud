"""Where RimWorld draws a held weapon and the hands on it, for every facing and state.

Ported from RimWorld 1.7 (PawnRenderUtility.DrawCarriedWeapon / DrawEquipmentAiming, EquipmentUtility.Recoil,
JitterHandler) and the grip data of Show Me Your Hands (https://steamcommunity.com/sharedfiles/filedetails/?id=2475965842).

Units are RimWorld cells: x to the right, y up on screen. Angles are clockwise from north. States:
  rest     not in combat: the weapon is not shown
  drafted  in combat, no action: the weapon is held across the body, pointing to screen right (left when facing west)
  attack   aiming, shooting or striking: the weapon goes 0.4 cells towards the target
"""
import math

CARRY_AT = {'north': (0, -.11), 'east': (.22, -.22), 'south': (0, -.22), 'west': (-.22, -.22)}
FACING_ANGLE = {'north': 0, 'east': 90, 'south': 180, 'west': 270}
MELEE = -65  # equippedAngleOffset of swords, clubs, axes and hammers; spears use -25, guns and bows 0

# Grip points along the weapon, measured from the middle of its picture, weapon pointing right. Off hand None: one-handed.
CLASSES = {
    'melee one-handed': dict(offset=MELEE, main=(-.300, .005), off=None),
    'melee two-handed': dict(offset=MELEE, main=(-.309, .000), off=(-.095, -.010)),
    'ranged one-handed': dict(offset=0, main=(-.185, -.070), off=None),
    'ranged two-handed': dict(offset=0, main=(-.235, -.105), off=(.205, -.040)),
}

def _turn(p, clockwise):
    a = math.radians(clockwise)
    return p[0] * math.cos(a) + p[1] * math.sin(a), -p[0] * math.sin(a) + p[1] * math.cos(a)

def pose(kind, facing, state, aim=None, grips=None):
    """None at rest, else: at (middle of the weapon), axis (where it points), flip, main, off (hand positions), behind."""
    if state == 'rest':
        return None
    w = {**CLASSES[kind], **(grips or {})}
    if state == 'drafted':
        at, aim = CARRY_AT[facing], 217 if facing == 'west' else 143
    else:
        aim = FACING_ANGLE[facing] if aim is None else aim
        at = _turn((0, .4), aim)
    flip = 200 < aim < 340
    turn = aim - 90 + (-180 - w['offset'] if flip else w['offset'])
    side = -1 if flip else 1
    def grip(g):
        if g is None:
            return None
        x, y = _turn((side * g[0], g[1]), turn)
        return at[0] + x, at[1] + y
    return dict(at=at, axis=((270 if flip else 90) + turn) % 360, flip=flip, main=grip(w['main']), off=grip(w['off']), behind=facing == 'north')

def strike_offset(aim, ticks):
    """The whole body lunges half a cell at the target and slides back (0.018 cells per tick, at most 0.35 away)."""
    return _turn((0, max(0, .35 - .018 * ticks)), aim)

def recoil(aim, ticks, power=1, relaxation=10, sign=1):
    """Shift and extra turn of a gun after a shot. RimWorld picks the sign at random for each shot."""
    t = min(1, ticks / relaxation)
    if ticks >= relaxation:
        return (0, 0), 0
    left = power * (1 - t)
    angle = sign * 3 * t * left
    return _turn((sign * .02 * t * left, -.05 * t * left), aim + angle), angle

# Any number of hands. Qud marks each hand with a side and, with extra arms, a row; one item may fill several hands.
RIGHT, LEFT, UPPER, LOWER, MIDDLE = 2, 1, 4, 8, 32  # XRL.World.Anatomy laterality bits
ROW_GAP = .24
SIDE_AT = .38  # a free hand hangs this far from the middle

def rows(hands):
    """Height for each hand, in order. Upper row first; hands that share a tag get rows of their own, however many there are."""
    order, keys, seen = (UPPER, 0, MIDDLE, LOWER), [], {}
    for h in hands:
        bit = next((b for b in (UPPER, MIDDLE, LOWER) if h['laterality'] & b), 0)
        tag = (bit, h['laterality'] & (RIGHT | LEFT))
        seen[tag] = seen.get(tag, -1) + 1
        keys.append((order.index(bit), seen[tag]))
    levels = sorted(set(keys))
    gap = min(ROW_GAP, .72 / max(1, len(levels) - 1))  # many rows move closer together
    return [((len(levels) - 1) / 2 - levels.index(k)) * gap for k in keys]

def arrange(hands, facing, state, striking=None, aim=None):
    """Place every weapon and hand. hands: dicts with laterality and, when holding something, item (id) and kind.

    The first item keeps RimWorld's pose. Items on the same side repeat it on their own row; items on the other side mirror it,
    so two weapons cross in front of the body. Only the striking item takes the attack pose. Returns a list, back to front:
    dicts with item (None for a free hand), pose, and hand points.
    """
    high = rows(hands)
    drawn, done, first = [], set(), None
    for h, lift in zip(hands, high):
        item, side = h.get('item'), h['laterality'] & (RIGHT | LEFT)
        if item is not None and item in done:
            continue  # already drawn: this hand is the off hand of a two-handed weapon
        q = None
        if item is not None:
            done.add(item)
            first = side if first is None else first
            q = pose(h['kind'], facing, 'attack' if state == 'attack' and item == striking else 'rest' if state == 'rest' else 'drafted', aim)
        if q is None:
            if facing in ('east', 'west'):
                near = side == (RIGHT if facing == 'east' else LEFT)
                x, behind = (.05 if near else .16) * (1 if facing == 'east' else -1), not near
            else:
                x, behind = SIDE_AT * (-1 if (side == RIGHT) == (facing == 'south') else 1), False
            drawn.append(dict(item=None, pose=None, hands=[(x, -.10 + lift)], behind=behind))
            continue
        struck = state == 'attack' and item == striking
        other = side != first and not struck
        def put(p):
            if p is None:
                return None
            x, y = p
            if other and facing in ('north', 'south'):
                x = -x
            elif other:
                x += .10 if facing == 'east' else -.10
            return x, y + (0 if struck else lift)
        q = {**q, 'at': put(q['at']), 'main': put(q['main']), 'off': put(q['off'])}
        if other and facing in ('north', 'south'):
            q['axis'], q['flip'] = (360 - q['axis']) % 360, not q['flip']
        behind = q['behind'] or (other and facing in ('east', 'west'))
        drawn.append(dict(item=item, pose=q, hands=[p for p in (q['main'], q['off']) if p], behind=behind))
    drawn.sort(key=lambda d: (not d['behind'], d['item'] is not None and state == 'attack' and d['item'] == striking))
    return drawn
