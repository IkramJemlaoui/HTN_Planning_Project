from pyhop import hop

# The initial state
def initial_state():
    # Robot position
    state = hop.State('state0')
    state.robot_pos = 'loading_zone'
    # Robot hands – one for a bag, one for bricks
    state.bag_hand = None
    state.brick_hand = None

    # Stock of bricks
    state.stock = {
        'roof_brick':     {'red': 20},
        'wall_brick':     {'black': 30},
        'trunk_brick':    {'brown': 15},
        'branches_brick': {'brown': 21},
        'ground_brick':   {'blue': 33},
        'car_chassis':    {'black': 35},
        'car_body':       {'red': 36}
    }

    # Bags
    state.bags = {
        'house_bag': {},
        'tree_bag': {},
        'car_bag': {},
        'roof_bag': {},
        'main_bag': {}
    }

    # Set of completed bags
    state.ready = set()

    return state


# Zones
VALID_ZONES = {
    'loading_zone',
    'roof_zone',
    'wall_zone',
    'trunk_zone',
    'branches_zone',
    'ground_zone',
    'car_chassis_zone',
    'car_body_zone',
    'bags_zone',
    'ready_bags_zone'
}


# Primitive operator: move_robot
def move_robot(state, dest_zone):
    # Check valid zone
    if dest_zone not in VALID_ZONES:
        return False

    # Already there : no action
    if state.robot_pos == dest_zone:
        return False

    # Move to dest
    state.robot_pos = dest_zone
    return state


# Allowed bricks per bag
ALLOWED_BRICKS_IN_BAG = {
    'house_bag': {'wall_brick', 'ground_brick'},
    'tree_bag':  {'trunk_brick', 'branches_brick'},
    'car_bag':   {'car_chassis', 'car_body'},
    'roof_bag':  {'roof_brick'}
}


# Primitive operator: take_bricks 
def take_bricks(state, brick_type, color, quantity, bag_name):

    # Check bag_name is valid
    if bag_name not in ALLOWED_BRICKS_IN_BAG:
        return False

    # Check brick_type is allowed in this bag
    if brick_type not in ALLOWED_BRICKS_IN_BAG[bag_name]:
        return False

    # Check stock availability
    if brick_type not in state.stock:
        return False

    if color not in state.stock[brick_type]:
        return False

    if state.stock[brick_type][color] < quantity:
        return False

    # Decrease stock
    state.stock[brick_type][color] -= quantity

    # Add bricks to the bag
    if bag_name not in state.bags:
        state.bags[bag_name] = {}

    if brick_type not in state.bags[bag_name]:
        state.bags[bag_name][brick_type] = {}

    if color not in state.bags[bag_name][brick_type]:
        state.bags[bag_name][brick_type][color] = 0

    # Add quantity
    state.bags[bag_name][brick_type][color] += quantity

    return state


# Primitive operator: pack_bag
def pack_bag(state, sub_bag, main_bag):

    # Check that sub_bag is ready
    if sub_bag not in state.ready:
        return False

    if main_bag not in state.bags:
        state.bags[main_bag] = {}

    if 'sub_bags' not in state.bags[main_bag]:
        state.bags[main_bag]['sub_bags'] = set()

    # Add sub_bag to main_bag
    state.bags[main_bag]['sub_bags'].add(sub_bag)

    return state


# Primitive operator: mark_ready
def mark_ready(state, bag_name):

    # Bag must exist
    if bag_name not in state.bags:
        return False

    if bag_name in state.ready:
        return False

    # Mark bag as ready
    state.ready.add(bag_name)
    return state


# Primitive operator:  pick_bag, drop_bag

def pick_bag(state, bag_name):
    if state.bag_hand is not None:
        return False
    if bag_name not in state.bags:
        return False
    state.bag_hand = bag_name
    return state


def drop_bag(state):
    if state.bag_hand is None:
        return False
    state.bag_hand = None
    return state

# Primitive operator: pick_bricks
def pick_bricks(state, brick_type, color, quantity):
    if state.brick_hand is not None:
        return False

    if brick_type not in state.stock:
        return False
    if color not in state.stock[brick_type]:
        return False
    if state.stock[brick_type][color] < quantity:
        return False

    state.stock[brick_type][color] -= quantity
    state.brick_hand = (brick_type, color, quantity)
    return state

# Primitive operator:  put_bricks_in_held_bag
def put_bricks_in_held_bag(state):
    if state.bag_hand is None:
        return False
    if state.brick_hand is None:
        return False

    bag_name = state.bag_hand
    brick_type, color, quantity = state.brick_hand

    if bag_name not in state.bags:
        state.bags[bag_name] = {}
    if brick_type not in state.bags[bag_name]:
        state.bags[bag_name][brick_type] = {}
    if color not in state.bags[bag_name][brick_type]:
        state.bags[bag_name][brick_type][color] = 0

    state.bags[bag_name][brick_type][color] += quantity

    state.brick_hand = None
    return state


def prepare_house_bag(state, wall_color, ground_color):
    return [
        ('move_robot', 'bags_zone'),
        ('pick_bag', 'house_bag'),

        ('move_robot', 'wall_zone'),
        ('pick_bricks', 'wall_brick', wall_color, 4),
        ('put_bricks_in_held_bag',),

        ('move_robot', 'ground_zone'),
        ('pick_bricks', 'ground_brick', ground_color, 4),
        ('put_bricks_in_held_bag',),

        ('move_robot', 'ready_bags_zone'),
        ('mark_ready', 'house_bag'),
        ('drop_bag',),

        ('move_robot', 'loading_zone')
    ]

hop.declare_methods('prepare_house_bag', prepare_house_bag)


def prepare_tree_bag(state, trunk_color, branches_color):
    return [
        ('move_robot', 'bags_zone'),
        ('pick_bag', 'tree_bag'),

        ('move_robot', 'trunk_zone'),
        ('pick_bricks', 'trunk_brick', trunk_color, 3),
        ('put_bricks_in_held_bag',),

        ('move_robot', 'branches_zone'),
        ('pick_bricks', 'branches_brick', branches_color, 3),
        ('put_bricks_in_held_bag',),

        ('move_robot', 'ready_bags_zone'),
        ('mark_ready', 'tree_bag'),
        ('drop_bag',),

        ('move_robot', 'loading_zone')
    ]

hop.declare_methods('prepare_tree_bag', prepare_tree_bag)


def prepare_car_bag(state, chassis_color, body_color):
    return [
        ('move_robot', 'bags_zone'),
        ('pick_bag', 'car_bag'),

        ('move_robot', 'car_chassis_zone'),
        ('pick_bricks', 'car_chassis', chassis_color, 1),
        ('put_bricks_in_held_bag',),

        ('move_robot', 'car_body_zone'),
        ('pick_bricks', 'car_body', body_color, 1),
        ('put_bricks_in_held_bag',),

        ('move_robot', 'ready_bags_zone'),
        ('mark_ready', 'car_bag'),
        ('drop_bag',),

        ('move_robot', 'loading_zone')
    ]

hop.declare_methods('prepare_car_bag', prepare_car_bag)


def prepare_roof_bag(state, roof_color):
    return [
        ('move_robot', 'bags_zone'),
        ('pick_bag', 'roof_bag'),

        ('move_robot', 'roof_zone'),
        ('pick_bricks', 'roof_brick', roof_color, 4),
        ('put_bricks_in_held_bag',),

        ('move_robot', 'ready_bags_zone'),
        ('mark_ready', 'roof_bag'),
        ('drop_bag',),

        ('move_robot', 'loading_zone')
    ]

hop.declare_methods('prepare_roof_bag', prepare_roof_bag)


def prepare_order(state, order):
    return [
        ('prepare_house_bag', order['house_wall'], order['house_ground']),
        ('prepare_tree_bag', order['tree_trunk'], order['tree_branches']),
        ('prepare_car_bag', order['car_chassis'], order['car_body']),
        ('prepare_roof_bag', order['roof']),

        ('pack_bag', 'house_bag', 'main_bag'),
        ('pack_bag', 'tree_bag', 'main_bag'),
        ('pack_bag', 'car_bag', 'main_bag'),
        ('pack_bag', 'roof_bag', 'main_bag'),
        ('mark_ready', 'main_bag')
    ]

hop.declare_methods('prepare_order', prepare_order)


hop.declare_operators(
    move_robot,
    take_bricks,
    pack_bag,
    mark_ready,
    pick_bag,          
    drop_bag,          
    pick_bricks,       
    put_bricks_in_held_bag  
)


if __name__ == '__main__':
    state = initial_state()

    order = {
        'house_wall': 'black',
        'house_ground': 'blue',
        'tree_trunk': 'brown',
        'tree_branches': 'brown',
        'car_chassis': 'black',
        'car_body': 'red',
        'roof': 'red'
    }

    plan = hop.plan(
        state,
        [('prepare_order', order)],
        hop.get_operators(),
        hop.get_methods(),
        verbose=1
    )

    print("\nPlan:", plan)
    if plan is None:
        print("No plan found for prepare_order")
    else:
        print("Number of primitive actions:", len(plan))

        ops = hop.get_operators()
        for step in plan:
            name = step[0]
            args = step[1:]
            result = ops[name](state, *args)
            if result is False:
                print("Execution error on:", step)
                break

        print("Ready bags after execution:", state.ready)
        print("House bag contents:", state.bags['house_bag'])
        print("Tree bag contents:", state.bags['tree_bag'])
        print("Car bag contents:", state.bags['car_bag'])
        print("Roof bag contents:", state.bags['roof_bag'])
        print("Main bag content:", state.bags['main_bag'])
        print("Order ready? main_bag in ready:", 'main_bag' in state.ready)
