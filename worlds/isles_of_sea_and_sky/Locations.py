from BaseClasses import Location
import typing

from .Options import IslesOfSeaAndSkyOptions

class AdvData(typing.NamedTuple):
    id: typing.Optional[int]
    region: str

class IslesOfSeaAndSkyAdvancement(Location):
    game: str = "Isles Of Sea And Sky"

# Generates a dictionary of location name to advData containing every possible location across all options
def generate_master_location_list() -> dict[str, AdvData]:
    return _flatten_area_item_location_dict(_get_master_area_item_location_dictionary())

# Generates a dictionary of location name to advData including locations that should be included in the world for the given options
def generate_location_data_table(options: IslesOfSeaAndSkyOptions) -> dict[str, AdvData]:
    # Amalgamate locations from all the tables
    locations = _flatten_area_item_location_dict(_isles_of_sea_and_sky_locations)

    if options.circlet_content_enabled: locations.update(_flatten_area_item_location_dict(_mysterious_locations));
    if options.shuffle_meteorites: locations.update(_flatten_area_item_location_dict(_meteorite_locations));
    if options.circlet_content_enabled & options.shuffle_meteorites:
        locations.update(_flatten_area_item_location_dict(_mysterious_meteorite_locations))

    if options.shuffle_notes: locations.update(_flatten_area_item_location_dict(_note_locations));

    # if False & self.options.enable_locksanity: locations.update(locksanity_table);

    if options.enable_snakesanity:
        locations.update(_flatten_area_item_location_dict(_snakesanity_locations))
        if options.circlet_content_enabled: locations.update(_flatten_area_item_location_dict(_mysterious_snakesanity_locations));
        if options.shuffle_meteorites: locations.update(_flatten_area_item_location_dict(_meteorite_snakesanity_locations));
        if options.circlet_content_enabled & options.shuffle_meteorites:
            locations.update(_flatten_area_item_location_dict(_mysterious_meteorite_snakesanity_locations))

    # if False & self.options.include_seashells: locations.update(seashell_table);
    # if False & self.options.include_jellyfish: locations.update(jellyfish_table);
    # if False & self.options.secretsanity: locations.update(secrets_table);

    locations.update(_flatten_area_item_location_dict(_miscellaneous_locations))

    return locations

# Generates the location groups for this apworld
def generate_location_groups() -> dict[str, set[str]]:
    master_location_dictionary = _get_master_area_item_location_dictionary()

    location_groups: dict[str, set[str]] = {}

    # Location groups by area
    for area_name in master_location_dictionary:
        location_groups[area_name] = {
            location_name
            for item_type, location_names in master_location_dictionary[area_name].items()
            for location_name in location_names.keys()
        }
    # Location groups by item
    item_group_names = [
        "Rune Stones",
        "Elemental Quests",
        "Legendary Items",
        "Stone Tablets",
        "Fire Keys",
        "Big Bells",
        "Elemental Shards",
        "Ancient Keys",
        "Topaz",
        "Sapphire",
        "Ruby",
        "Diamond",
        "Obsidian",
        "Star Pieces",
        "Pyramidions",
        "Meteorite",
        "Music Notes",
        "Snakeblocks",
        "Damsnakes"
    ]
    for item_group_name in item_group_names:
        location_groups[item_group_name] = {
            location_name
            for area_name in master_location_dictionary.keys()
            for location_name in master_location_dictionary[area_name].get(item_group_name, {}).keys()
        }

    # Primary Location groups
    primary_areas = [
        "Stony Cliffs",
        "Tidal Reef",
        "Raging Volcano",
        "Frozen Spire"
    ]
    primary_item_types = [
        "Rune Stones",
        "Elemental Quests",
        "Legendary Items"
    ]
    for primary_item_type in primary_item_types:
        location_groups["Primary " + primary_item_type] = {
            location_name
            for area_name in primary_areas
            for location_name in master_location_dictionary[area_name].get(primary_item_type, {})
        }

    # Gem Location Groups
    location_groups["Primary Gems"] = {
        *location_groups["Topaz"],
        *location_groups["Sapphire"],
        *location_groups["Ruby"],
        *location_groups["Diamond"],
    }
    location_groups["Gems"] = {
        *location_groups["Primary Gems"],
        *location_groups["Obsidian"]
    }

    # non auto generated location groups
    location_groups["Music Puzzles"] = {
        "Stony Cliffs D1 - Music Puzzle Star Piece 1",
        "Stony Cliffs D1 - Music Puzzle Star Piece 2",
        "Stony Cliffs D1 - Music Puzzle Star Piece 3",
        "Tidal Reef B0 - Music Puzzle Star Piece 1",
        "Tidal Reef B0 - Music Puzzle Star Piece 2",
        "Tidal Reef B0 - Music Puzzle Star Piece 3",
        "Raging Volcano B3 - Music Puzzle Star Piece 1",
        "Raging Volcano B3 - Music Puzzle Star Piece 2",
        "Raging Volcano B3 - Music Puzzle Star Piece 3",
        "Frozen Spire B4 - Music Puzzle Star Piece 1",
        "Frozen Spire B4 - Music Puzzle Star Piece 2",
        "Frozen Spire B4 - Music Puzzle Star Piece 3"
    }

    location_groups["Meta Puzzles"] = {
        "Stony Cliffs A2 - Ancient Key",
        "Stony Cliffs A2 - Obsidian",
        "Stony Cliffs A2 - Tablet Puzzle Star Piece",
        "Tidal Reef C4 - Ancient Key",
        "Tidal Reef C4 - Obsidian",
        "Tidal Reef C4 - Shell Puzzle Star Piece",
        "Raging Volcano D4 - Ancient Key",
        "Raging Volcano D4 - Obsidian",
        "Raging Volcano D4 - Idol Puzzle Star Piece",
        "Frozen Spire A1 - Ancient Key",
        "Frozen Spire A1 - Obsidian",
        "Frozen Spire A1 - Glyph Puzzle Star Piece"
    }

    return location_groups

def _get_master_area_item_location_dictionary():
    location_tables = [
        _isles_of_sea_and_sky_locations,
        _mysterious_locations,
        _meteorite_locations,
        _mysterious_meteorite_locations,
        _note_locations,
        _snakesanity_locations,
        _mysterious_snakesanity_locations,
        _meteorite_snakesanity_locations,
        _mysterious_meteorite_snakesanity_locations,
        _miscellaneous_locations
    ]

    # Amalgamate a Master table of all locations
    # By the way, it is way too easy to accidentally return a mutable part of one of the dictionaries.
    # Make sure that never happens... Or else we won't have a fun time debugging it
    master_location_table: dict[str, dict[str, dict[str, AdvData]]] = {}
    for table in location_tables:
        for area_name in table:
            if area_name not in master_location_table:
                master_location_table[area_name] = {}
            for item_type in table[area_name]:
                if item_type not in master_location_table[area_name]:
                    master_location_table[area_name][item_type] = {}
                master_location_table[area_name][item_type].update(table[area_name][item_type])
    return master_location_table

def _flatten_area_item_location_dict(location_dict: dict[str, dict[str, dict[str, AdvData]]]) -> dict[str, AdvData]:
    flattened: dict[str, AdvData] = {
        location_name: adv_data
        for area_name, item_types in location_dict.items()
        for item_type, location_names in item_types.items()
        for location_name, adv_data in location_names.items()
    }
    return flattened


# - - - - - - - - - - - - - - - - - - - -
# Base Game Locations


_isles_of_sea_and_sky_locations: dict[str, dict[str, dict[str, AdvData]]] = {
    "Ancient Isle": {
        "Ancient Keys": {
            "Ancient Isle A1 - Ancient Key": AdvData(100011711, "Ancient Isle - Origin"),
            "Ancient Isle A2 - SE - Ancient Key": AdvData(100020606, "Ancient Isle - Origin"),
            "Ancient Isle A2 - NW - Ancient Key": AdvData(100020303, "Ancient Isle - Origin"), # Topaz quest
            "Ancient Isle A3 - N - Ancient Key": AdvData(100031403, "Ancient Isle - Origin"),
            "Ancient Isle A3 - S - Ancient Key": AdvData(100031110, "Ancient Isle - Origin"),
            "Ancient Isle A3 - E - Ancient Key": AdvData(100032006, "Ancient Isle - Origin"),
            "Ancient Isle B3 - Ancient Key": AdvData(100131706, "Ancient Isle - Origin"),
            "Ancient Isle C1 - Ancient Key": AdvData(100211507, "Ancient Isle - Origin"),
            "Ancient Isle C2 - Ancient Key": AdvData(100221211, "Ancient Isle - Origin"),
            "Ancient Isle C3 - Ancient Key": AdvData(100231806, "Ancient Isle - Origin")
        },
        "Star Pieces": {
            "Ancient Isle A1 - Star Piece": AdvData(100011708, "Ancient Isle - West"),
            "Ancient Isle B1 - Star Piece": AdvData(100110812, "Ancient Isle - West"),
            "Ancient Isle C0 - Star Piece": AdvData(100201308, "Ancient Isle - Origin")
        }
    },
    "Stony Cliffs": {
        "Rune Stones": {
            "Stony Cliffs C0 - Topaz Rune Stone": AdvData(101201806, "Stony Cliffs - God Altar")
        },
        "Elemental Quests": {
            "Stony Cliffs C0 - Topaz Quest Complete": AdvData(99901201, "Stony Cliffs - God Altar")
        },
        "Legendary Items": {
            "Stone Dungeon C1 - Gopher Gloves": AdvData(102210609, "Stone Dungeon - Gopher Vault")
        },
        "Stone Tablets": {
            "Stony Cliffs E3 - Gold Stone Tablet": AdvData(101431110, "Stony Cliffs - Golden Stone"),
            "Stone Dungeon A1 - Blue Stone Tablet": AdvData(102011309, "Stone Dungeon - West Tunnels")
        },
        "Ancient Keys": {
            "Stony Cliffs A2 - Ancient Key": AdvData(101020909, "Stony Cliffs - Tablet Slot"), # blue & gold tablet
            "Stony Cliffs B0 - NW1 - Ancient Key": AdvData(101100206, "Stony Cliffs - Phoenix"), # 1 ancient key
            "Stony Cliffs B0 - NW2 - Ancient Key": AdvData(101100205, "Stony Cliffs - Phoenix"), # 1 ancient key
            "Stony Cliffs B0 - NW3 - Ancient Key": AdvData(101100204, "Stony Cliffs - Phoenix"), # 1 ancient key
            "Stony Cliffs B1 - Ancient Key": AdvData(101110404, "Stony Cliffs - Phoenix"),
            "Stony Cliffs B2 - Ancient Key": AdvData(101122103, "Stony Cliffs - God Altar"),
            "Stony Cliffs B4 - Ancient Key": AdvData(101141707, "Stony Cliffs - South Star Stone"),
            "Stony Cliffs C0 - Ancient Key": AdvData(101202212, "Stony Cliffs - God Altar"),
            "Stony Cliffs D3 - Ancient Key": AdvData(101330111, "Stony Cliffs - South Coast"),
            "Stony Cliffs E2 - Ancient Key": AdvData(101420103, "Stony Cliffs - God Altar"), # t rune, r rune

            "Stone Dungeon B1 - Ancient Key": AdvData(102111708, "Stone Dungeon - Dirt Chamber"), # gopher gloves
            "Stone Dungeon C1 - Ancient Key": AdvData(102210411, "Stone Dungeon - Gopher Vault"), # topaz rune, gopher gloves
            "Stone Dungeon D0 - Ancient Key": AdvData(102301109, "Stone Dungeon - North Tunnels"), # gopher gloves
            "Stone Dungeon D2 - Ancient Key": AdvData(102320211, "Stone Dungeon - Vault Door"), # t quest
            "Stone Dungeon E2 - Ancient Key": AdvData(102420803, "Stone Dungeon - Earth Chamber")
        },
        "Topaz": {
            "Stony Cliffs B0 - Topaz": AdvData(101101510, "Stony Cliffs - Phoenix"),
            "Stony Cliffs B1 - Topaz": AdvData(101110112, "Stony Cliffs - Phoenix"),
            "Stony Cliffs B2 - Topaz": AdvData(101121212, "Stony Cliffs - South Coast"),
            "Stony Cliffs C0 - Topaz": AdvData(101200506, "Stony Cliffs - God Altar"),
            "Stony Cliffs C2 - W - Topaz": AdvData(101220904, "Stony Cliffs - South Coast"),
            "Stony Cliffs C2 - E - Topaz": AdvData(101221504, "Stony Cliffs - God Altar"),
            "Stony Cliffs C3 - N - Topaz": AdvData(101232107, "Stony Cliffs - God Altar"),
            "Stony Cliffs C3 - S - Topaz": AdvData(101232110, "Stony Cliffs - God Altar"),
            "Stony Cliffs D2 - Topaz": AdvData(101321605, "Stony Cliffs - God Altar"),

            "Stone Dungeon C1 - Topaz": AdvData(102211512, "Stone Dungeon - Dirt Chamber")  # Rq: gopher gloves
        },
        "Obsidian": {
            "Stony Cliffs A2 - Obsidian": AdvData(101021409, "Stony Cliffs - Tablet Slot"), # stone tablet blue, tablet gold
            "Stony Cliffs D1 - Obsidian": AdvData(101312204, "Stony Cliffs - God Altar")
        },
        "Star Pieces": {
            "Stony Cliffs A1 - Star Piece": AdvData(101010512, "Stony Cliffs - West Star Stone"), # 5 stars
            "Stony Cliffs B2 - Star Piece": AdvData(101121405, "Stony Cliffs - South Coast"), # t quest
            "Stony Cliffs B3 - Star Piece": AdvData(101130212, "Stony Cliffs - Tablet Slot"), # t quest
            "Stony Cliffs B4 - Star Piece": AdvData(101140303, "Stony Cliffs - South Star Stone"), # g globes t quest
            "Stony Cliffs C0 - Star Piece": AdvData(101200112, "Stony Cliffs - God Altar"), # t quest
            "Stony Cliffs C1 - Star Piece": AdvData(101212011, "Stony Cliffs - God Altar"), # t quest
            "Stony Cliffs C4 - Star Piece": AdvData(101240208, "Stony Cliffs - South Star Stone"), # g gloves t quest
            "Stony Cliffs D3 - N - Star Piece": AdvData(101332203, "Stony Cliffs - Windy Cliff"), # 20 star pieces, t quest, d quest. g gloves
            "Stony Cliffs D3 - S - Star Piece": AdvData(101332007, "Stony Cliffs - Windy Cliff"), # 20 star pieces, t quest, d quest
            "Stony Cliffs E1 - Star Piece": AdvData(101410412, "Stony Cliffs - God Altar"),
            "Stony Cliffs E4 - Star Piece": AdvData(101440203, "Stony Cliffs - South-East"),

            "Stone Dungeon B1 - Star Piece": AdvData(102110412, "Stone Dungeon - Dirt Chamber"), # g gloves
            "Stone Dungeon C1 - Star Piece": AdvData(102210506, "Stone Dungeon - Gopher Vault"), # g gloves
            "Stone Dungeon C3 - Star Piece": AdvData(102230803, "Stone Dungeon - Vault Door"), # t quest
            "Stone Dungeon E1 - Star Piece": AdvData(102410905, "Stone Dungeon - Earth Chamber"), # t quest
            "Stone Dungeon E2 - Star Piece": AdvData(102421209, "Stone Dungeon - East Tunnels"), # g gloves, f flippers

            "Stony Cliffs D1 - Music Puzzle Star Piece 1": AdvData(99901311, "Stony Cliffs - God Altar"), # t rune, t quest, ancient key
            "Stony Cliffs D1 - Music Puzzle Star Piece 2": AdvData(99901312, "Stony Cliffs - God Altar"), # t rune, t quest, ancient key
            "Stony Cliffs D1 - Music Puzzle Star Piece 3": AdvData(99901313, "Stony Cliffs - God Altar"), # t rune, t quest, ancient key
            "Stony Cliffs A2 - Tablet Puzzle Star Piece": AdvData(99901021, "Stony Cliffs - Tablet Slot") # blue & gold tablet
        }
    },
    "Tidal Reef": {
        "Rune Stones": {
            "Tidal Reef C0 - Sapphire Rune Stone": AdvData(103201712, "Tidal Reef - God Altar")
        },
        "Elemental Quests": {
            "Tidal Reef C0 - Sapphire Quest Complete": AdvData(99903201, "Tidal Reef - God Altar")
        },
        "Legendary Items": {
            "Tidal Reef A4 - Frog Flippers": AdvData(103041606, "Tidal Reef - South-West")
        },
        "Ancient Keys": {
            "Tidal Reef A0 - E - Ancient Key": AdvData(103002110, "Tidal Reef - North-West Low Tide"),
            "Tidal Reef A0 - S - Ancient Key": AdvData(103001712, "Tidal Reef - God Altar"), # frog flippers
            "Tidal Reef A2 - Ancient Key": AdvData(103021007, "Tidal Reef - West Star Stone"), # s quest + (k cloak | 30 star pieces)
            "Tidal Reef B3 - Ancient Key": AdvData(103132208, "Tidal Reef - God Altar"), # frog flippers
            "Tidal Reef C0 - Ancient Key": AdvData(103200408, "Tidal Reef - God Altar"), # s quest
            "Tidal Reef C2 - Ancient Key": AdvData(103222109, "Tidal Reef - God Altar"),
            "Tidal Reef C3 - W - Ancient Key": AdvData(103230306, "Tidal Reef - God Altar"), # d rune
            "Tidal Reef C3 - NE1 - Ancient Key": AdvData(103231903, "Tidal Reef - Shell Puzzle"), # frog flippers, s quest
            "Tidal Reef C3 - NE2 - Ancient Key": AdvData(103231803, "Tidal Reef - Shell Puzzle"), # frog flippers, s quest
            "Tidal Reef C3 - NE3 - Ancient Key": AdvData(103231703, "Tidal Reef - Shell Puzzle"), # frog flippers, s quest
            "Tidal Reef C4 - Ancient Key": AdvData(103241203, "Tidal Reef - Shell Puzzle"), # shell puzzle, f flippers, s rune?
            "Tidal Reef D0 - Ancient Key": AdvData(103301307, "Tidal Reef - God Altar"), # s rune frog flippers
            "Tidal Reef D1 - Ancient Key": AdvData(103311203, "Tidal Reef - God Altar"), # frog flippers
            "Tidal Reef D2 - Ancient Key": AdvData(103321204, "Tidal Reef - Shell Puzzle")  # s rune, s quest
        },
        "Sapphire": {
            "Tidal Reef A1 - Sapphire": AdvData(103011909, "Tidal Reef - God Altar"), # frog flippers
            "Tidal Reef B2 - N - Sapphire": AdvData(103121703, "Tidal Reef - God Altar"),
            "Tidal Reef B2 - S - Sapphire": AdvData(103120911, "Tidal Reef - God Altar"), # Ancient Key
            "Tidal Reef C0 - Sapphire": AdvData(103202012, "Tidal Reef - God Altar"), # s rune
            "Tidal Reef C2 - N - Sapphire": AdvData(103220803, "Tidal Reef - God Altar"), # s quest
            "Tidal Reef C2 - W - Sapphire": AdvData(103220306, "Tidal Reef - God Altar"),
            "Tidal Reef D1 - Sapphire": AdvData(103311811, "Tidal Reef - East"),
            "Tidal Reef D2 - N - Sapphire": AdvData(103320503, "Tidal Reef - Shell Puzzle"), # s rune stone
            "Tidal Reef D2 - W - Sapphire": AdvData(103320206, "Tidal Reef - God Altar"),
            "Tidal Reef D3 - Sapphire": AdvData(103331803, "Tidal Reef - Shell Puzzle")  # Ancient Key
        },
        "Obsidian": {
            "Tidal Reef C4 - Obsidian": AdvData(103241803, "Tidal Reef - Shell Puzzle"), # shell puzzle, f flippers
            "Tidal Reef D0 - Obsidian": AdvData(103301004, "Tidal Reef - God Altar")
        },
        "Star Pieces": {
            "Tidal Reef A0 - Star Piece": AdvData(103002003, "Tidal Reef - North-West"),
            "Tidal Reef A2 - N - Star Piece": AdvData(103020803, "Tidal Reef - West Star Stone"),
            "Tidal Reef A2 - S - Star Piece": AdvData(103021312, "Tidal Reef - West Star Stone"), # f flippers s quest
            "Tidal Reef A4 - Star Piece": AdvData(103042108, "Tidal Reef - Phoenix"), # f flippers
            "Tidal Reef B1 - Star Piece": AdvData(103110412, "Tidal Reef - God Altar"), # s quest
            "Tidal Reef B4 - Star Piece": AdvData(103142208, "Tidal Reef - Phoenix"),
            "Tidal Reef C0 - Star Piece": AdvData(103201807, "Tidal Reef - God Altar"), # s quest
            "Tidal Reef C1 - W - Star Piece": AdvData(103210204, "Tidal Reef - God Altar"), # Ancient Key x3
            "Tidal Reef C1 - E - Star Piece": AdvData(103211207, "Tidal Reef - God Altar"),
            "Tidal Reef C2 - Star Piece": AdvData(103222207, "Tidal Reef - God Altar"), # s quest
            "Tidal Reef D2 - Star Piece": AdvData(103322012, "Tidal Reef - East"), # f flippers, s shirt
            "Tidal Reef D3 - Star Piece": AdvData(103331910, "Tidal Reef - Shell Puzzle"), # f flippers, ancient key
            "Tidal Reef E0 - W - Star Piece": AdvData(103400109, "Tidal Reef - East"), # f flippers | k cloak
            "Tidal Reef E0 - E - Star Piece": AdvData(103402005, "Tidal Reef - East"), # s quest & f flippers
            "Tidal Reef E2 - Star Piece": AdvData(103422008, "Tidal Reef - East"), # f flippers
            "Tidal Reef E3 - NE - Star Piece": AdvData(103432204, "Tidal Reef - East"), # s quest, t quest
            "Tidal Reef E3 - SW - Star Piece": AdvData(103430411, "Tidal Reef - East"), # s quest, t quest

            "Tidal Reef B0 - Music Puzzle Star Piece 1": AdvData(99903101, "Tidal Reef - God Altar"), # s quest
            "Tidal Reef B0 - Music Puzzle Star Piece 2": AdvData(99903102, "Tidal Reef - God Altar"), # s quest
            "Tidal Reef B0 - Music Puzzle Star Piece 3": AdvData(99903103, "Tidal Reef - God Altar"), # s quest
            "Tidal Reef C4 - Shell Puzzle Star Piece": AdvData(99903241, "Tidal Reef - Shell Puzzle") # shell puzzle, f flippers
        }
    },
    "Raging Volcano": {
        "Rune Stones": {
            "Raging Volcano C0 - Ruby Rune Stone": AdvData(104200107, "Raging Volcano - God Altar")
        },
        "Elemental Quests": {
            "Raging Volcano C0 - Ruby Quest Complete": AdvData(99904201, "Raging Volcano - God Altar")
        },
        "Legendary Items": {
            "Raging Volcano E0 - Salamander Shirt": AdvData(104400804, "Raging Volcano - Phoenix")
        },
        "Fire Keys": {
            "Raging Volcano A0 - Fire Key": AdvData(104001504, "Raging Volcano - North-West"),
            "Raging Volcano A4 - Fire Key": AdvData(104040510, "Raging Volcano - South Coast"),
            "Raging Volcano E4 - Fire Key": AdvData(104441503, "Raging Volcano - South Coast")
        },
        "Ancient Keys": {
            "Raging Volcano A1 - SE - Ancient Key": AdvData(104011611, "Raging Volcano - Turtle"), # s shirt
            "Raging Volcano A1 - SW - Ancient Key": AdvData(104011012, "Raging Volcano - Turtle"), # r rune, t rune
            "Raging Volcano A1 - NE - Ancient Key": AdvData(104012003, "Raging Volcano - Geyser Pass"),
            "Raging Volcano A2 - N - Ancient Key": AdvData(104022205, "Raging Volcano - Turtle"),
            "Raging Volcano A2 - S - Ancient Key": AdvData(104022112, "Raging Volcano - Turtle"), # salamander shirt
            "Raging Volcano B1 - N1 - Ancient Key": AdvData(104110703, "Raging Volcano - Key Triplets"), # r quest
            "Raging Volcano B1 - N2 - Ancient Key": AdvData(104110803, "Raging Volcano - Key Triplets"), # r quest
            "Raging Volcano B1 - N3 - Ancient Key": AdvData(104110903, "Raging Volcano - Key Triplets"), # r quest
            "Raging Volcano B4 - Ancient Key": AdvData(104140607, "Raging Volcano - South Coast"), # r quest
            "Raging Volcano C0 - Ancient Key": AdvData(104201806, "Raging Volcano - God Altar"), # r quest
            "Raging Volcano C1 - NE - Ancient Key": AdvData(104212105, "Raging Volcano - God Altar"), # r quest, s shirt
            "Raging Volcano C1 - SW - Ancient Key": AdvData(104210212, "Raging Volcano - God Altar"), # s shirt
            "Raging Volcano C3 - Ancient Key": AdvData(104231003, "Raging Volcano - God Altar"), # r quest, r rune
            "Raging Volcano D4 - Ancient Key": AdvData(104340806, "Raging Volcano - South Coast")  # idol puzzle
        },
        "Ruby": {
            "Raging Volcano A3 - N - Ruby": AdvData(104031005, "Raging Volcano - Triple Ruby Pit"),
            "Raging Volcano A3 - S - Ruby": AdvData(104031211, "Raging Volcano - Triple Ruby Pit"),
            "Raging Volcano A3 - NW - Ruby": AdvData(104030703, "Raging Volcano - South Coast"), # ancient key
            "Raging Volcano B2 - Ruby": AdvData(104122109, "Raging Volcano - God Altar"),
            "Raging Volcano C0 - Ruby": AdvData(104200112, "Raging Volcano - God Altar"), # ruby rune stone
            "Raging Volcano C2 - Ruby": AdvData(104220504, "Raging Volcano - God Altar"),
            "Raging Volcano D0 - Ruby": AdvData(104300603, "Raging Volcano - Phoenix"), # salamander shirt
            "Raging Volcano D1 - Ruby": AdvData(104311210, "Raging Volcano - God Altar"),
            # ruby rune stone or enter from phoenix (fire elementals)
            "Raging Volcano D2 - E - Ruby": AdvData(104321804, "Raging Volcano - God Altar"),
            "Raging Volcano D2 - W - Ruby": AdvData(104321004, "Raging Volcano - God Altar")  # ancient key
        },
        "Obsidian": {
            "Raging Volcano D4 - Obsidian": AdvData(104341606, "Raging Volcano - South Coast"), # idol puzzle
            "Raging Volcano E0 - Obsidian": AdvData(104401511, "Raging Volcano - Hot Spring") # salamander shirt
        },
        "Star Pieces": {
            "Raging Volcano B3 - Star Piece": AdvData(104132211, "Raging Volcano - Above Volcano"),
            "Raging Volcano B4 - Star Piece": AdvData(104142005, "Raging Volcano - South Coast"), # r quest
            "Raging Volcano C0 - Star Piece": AdvData(104202107, "Raging Volcano - God Altar"),
            "Raging Volcano C1 - Star Piece": AdvData(104210310, "Raging Volcano - God Altar"),
            "Raging Volcano C3 - Star Piece": AdvData(104231507, "Raging Volcano - Idol Room West"),
            "Raging Volcano D1 - N - Star Piece": AdvData(104310105, "Raging Volcano - Phoenix"), # r quest
            "Raging Volcano D1 - S - Star Piece": AdvData(104310109, "Raging Volcano - God Altar"), # ancient key x3
            "Raging Volcano D3 - W - Star Piece": AdvData(104330507, "Raging Volcano - Below Hot Spring"), # r quest
            "Raging Volcano D3 - S - Star Piece": AdvData(104331312, "Raging Volcano - Below Hot Spring"), # r quest, s shirt?
            "Raging Volcano D4 - Star Piece": AdvData(104340404, "Raging Volcano - Below Hot Spring"), # r quest, s shirt?, k cloak
            "Raging Volcano E0 - Star Piece": AdvData(104401704, "Raging Volcano - Phoenix"), # s shirt
            "Raging Volcano E1 - W - Star Piece": AdvData(104410106, "Raging Volcano - Phoenix"), # r quest
            "Raging Volcano E1 - E - Star Piece": AdvData(104411108, "Raging Volcano - Hot Spring"), # s shirt
            "Raging Volcano E3 - W - Star Piece": AdvData(104430106, "Raging Volcano - Below Hot Spring"),
            "Raging Volcano E3 - S - Star Piece": AdvData(104431212, "Raging Volcano - Below Hot Spring"), # r quest, s quest
            "Raging Volcano E3 - SE - Star Piece": AdvData(104431512, "Raging Volcano - Below Hot Spring"), # r quest, s quest

            "Raging Volcano B3 - Music Puzzle Star Piece 1": AdvData(99904131, "Raging Volcano - Lyre"), # r quest
            "Raging Volcano B3 - Music Puzzle Star Piece 2": AdvData(99904132, "Raging Volcano - Lyre"), # r quest
            "Raging Volcano B3 - Music Puzzle Star Piece 3": AdvData(99904133, "Raging Volcano - Lyre"), # r quest
            "Raging Volcano D4 - Idol Puzzle Star Piece": AdvData(99904341, "Raging Volcano - South Coast") # idol puzzle
        }
    },
    "Frozen Spire": {
        "Rune Stones": {
            "Frozen Spire C2 - Diamond Rune Stone": AdvData(105221405, "Frozen Spire")
        },
        "Elemental Quests": {
            "Frozen Spire C2 - Diamond Quest Complete": AdvData(99905221, "Frozen Spire")
        },
        "Legendary Items": {
            "Frozen Spire A0 - Kite Cloak": AdvData(105001805, "Frozen Spire - Post-Rune")
        },
        # TODO: Frozen Spire eggs and frozen key
        # "1 - Egg":         AdvData(991024, "Frozen Spire"), #Broken due to in-game randomness
        # "2 - Egg":         AdvData(991025, "Frozen Spire"), #Broken due to in-game randomness
        # "3 - Egg":         AdvData(991026, "Frozen Spire"), #Broken due to in-game randomness
        # "Wind Key[]":      AdvData(83505440 || 83505040 || 83505400, "Frozen Spire"), #Broken due to in-game randomness
        "Ancient Keys": {
            "Frozen Spire A1 - Ancient Key": AdvData(105011404, "Frozen Spire - Post-Rune"), # glyph puzzle
            "Frozen Spire A3 - Ancient Key": AdvData(105031307, "Frozen Spire"), # k cloak
            "Frozen Spire B1 - Ancient Key": AdvData(105111603, "Frozen Spire - Post-Rune"), # double check req
            "Frozen Spire C2 - Ancient Key": AdvData(105220705, "Frozen Spire"), # d quest
            "Frozen Spire C4 - Ancient Key": AdvData(105242109, "Frozen Spire"),
            "Frozen Spire D3 - Ancient Key": AdvData(105331507, "Frozen Spire"), # k cloak
            "Frozen Spire D4 - E - Ancient Key": AdvData(105341405, "Frozen Spire - Post-Rune"), # s rune
            "Frozen Spire D4 - NW1 - Ancient Key": AdvData(105340304, "Frozen Spire"), # d quest
            "Frozen Spire D4 - NW2 - Ancient Key": AdvData(105340404, "Frozen Spire"), # d quest
            "Frozen Spire D4 - NW3 - Ancient Key": AdvData(105340504, "Frozen Spire"), # d quest
            "Frozen Spire E2 - S - Ancient Key": AdvData(105421609, "Frozen Spire"), # d quest
            "Frozen Spire E2 - NE - Ancient Key": AdvData(105422203, "Frozen Spire"), # d quest
            "Frozen Spire E4 - E - Ancient Key": AdvData(105440806, "Frozen Spire - Post-Rune"), # d rune
            "Frozen Spire E4 - SW - Ancient Key": AdvData(105440310, "Frozen Spire - Post-Rune")  # k cloak, d quest
        },
        "Diamond": {
            "Frozen Spire B2 - Diamond": AdvData(105120303, "Frozen Spire"),
            "Frozen Spire C1 - W - Diamond": AdvData(105210910, "Frozen Spire - Post-Rune"), # d rune stone
            "Frozen Spire C1 - E - Diamond": AdvData(105211110, "Frozen Spire - Post-Rune"), # d rune stone
            "Frozen Spire C2 - Diamond": AdvData(105220906, "Frozen Spire - Post-Rune"), # diamond rune stone
            "Frozen Spire C3 - Diamond": AdvData(105230603, "Frozen Spire - Post-Rune"), # diamond quest complete
            "Frozen Spire C4 - Diamond": AdvData(105241004, "Frozen Spire"),
            "Frozen Spire D1 - E - Diamond": AdvData(105311612, "Frozen Spire - Post-Rune"), # d rune stone
            "Frozen Spire D1 - W - Diamond": AdvData(105310210, "Frozen Spire - Post-Rune"), # d rune stone
            "Frozen Spire D2 - Diamond": AdvData(105321303, "Frozen Spire"),
            "Frozen Spire D4 - Diamond": AdvData(105340803, "Frozen Spire")
        },
        "Obsidian": {
            "Frozen Spire B0 - Obsidian": AdvData(105100205, "Frozen Spire - Post-Rune"),
            "Frozen Spire A1 - Obsidian": AdvData(105010904, "Frozen Spire - Post-Rune")  # Glyph Puzzle
        },
        "Star Pieces": {
            "Frozen Spire A0 - Star Piece": AdvData(105001106, "Frozen Spire - Post-Rune"), # k cloak
            "Frozen Spire A3 - Star Piece": AdvData(105031012, "Frozen Spire"), # k cloak
            "Frozen Spire B0 - Star Piece": AdvData(105101606, "Frozen Spire - Post-Rune"),
            "Frozen Spire B1 - Star Piece": AdvData(105111309, "Frozen Spire"),
            "Frozen Spire B2 - S - Star Piece": AdvData(105120212, "Frozen Spire"),
            "Frozen Spire B2 - N - Star Piece": AdvData(105121703, "Frozen Spire"), # d quest
            "Frozen Spire B3 - Star Piece": AdvData(105131907, "Frozen Spire"), # d quest
            "Frozen Spire C2 - Star Piece": AdvData(105220204, "Frozen Spire"), # d quest
            "Frozen Spire C3 - NE - Star Piece": AdvData(105231703, "Frozen Spire"), # d rune
            "Frozen Spire C3 - SW - Star Piece": AdvData(105230211, "Frozen Spire"), # d rune
            "Frozen Spire D2 - Star Piece": AdvData(105320208, "Frozen Spire"), # k cloak
            "Frozen Spire D4 - Star Piece": AdvData(105341904, "Frozen Spire"),
            "Frozen Spire E1 - W - Star Piece": AdvData(105410209, "Frozen Spire - Post-Rune"), # k cloak, g gloves
            "Frozen Spire E1 - SE - Star Piece": AdvData(105410911, "Frozen Spire - Post-Rune"), # d quest, r quest
            "Frozen Spire E1 - SW - Star Piece": AdvData(105410711, "Frozen Spire - Post-Rune"), # d quest, r quest
            "Frozen Spire E2 - Star Piece": AdvData(105421004, "Frozen Spire"), # d quest
            "Frozen Spire E4 - Star Piece": AdvData(105440510, "Frozen Spire - Post-Rune"), # k cloak

            "Frozen Spire B4 - Music Puzzle Star Piece 1": AdvData(99905141, "Frozen Spire - Post-Rune"), # d quest
            "Frozen Spire B4 - Music Puzzle Star Piece 2": AdvData(99905142, "Frozen Spire - Post-Rune"), # d quest
            "Frozen Spire B4 - Music Puzzle Star Piece 3": AdvData(99905143, "Frozen Spire - Post-Rune"), # d quest
            "Frozen Spire A1 - Glyph Puzzle Star Piece": AdvData(99905011, "Frozen Spire - Post-Rune") # glyph puzzle
        }
    },
    "Serpent Stacks": {
        "Rune Stones": {
            "Serpent Stacks A1 - Obsidian Rune Stone": AdvData(106010410, "Serpent Stacks - Head")
        },
        "Elemental Quests": {
            "Serpent Stacks A1 - Obsidian Quest Complete": AdvData(106011103, "Serpent Stacks - Head")
        },
        "Obsidian": {
            "Serpent Stacks A1 - Obsidian": AdvData(106010412, "Serpent Stacks - Head")  # Obsidian rune stone
        },
        "Star Pieces": {
            "Serpent Stacks A1 - W - Star Piece": AdvData(106010311, "Serpent Stacks - Head"), # o quest
            "Serpent Stacks A1 - N - Star Piece": AdvData(106011403, "Serpent Stacks - Head"), # o quest
            "Serpent Stacks A2 - Star Piece": AdvData(106021904, "Serpent Stacks - Turtle"), # o quest
            "Serpent Stacks A3 - Star Piece": AdvData(106031705, "Serpent Stacks - Turtle"), #
            "Serpent Stacks A4 - NW - Star Piece": AdvData(106040304, "Serpent Stacks - Core"), # o quest, t quest
            "Serpent Stacks A4 - N - Star Piece": AdvData(106040903, "Serpent Stacks - Core"), # o quest, t quest
            "Serpent Stacks A6 - W - Star Piece": AdvData(106060204, "Serpent Stacks - Core"), # s quest, o quest
            "Serpent Stacks A6 - E - Star Piece": AdvData(106062111, "Serpent Stacks - Core"), # s quest, o quest
            "Serpent Stacks A7 - E - Star Piece": AdvData(106072212, "Serpent Stacks - Tail"), # r quest
            "Serpent Stacks A7 - W - Star Piece": AdvData(106070212, "Serpent Stacks - Tail"), # r quest
            "Serpent Stacks A8 - S - Star Piece": AdvData(106082011, "Serpent Stacks - Tail"), # d quest
            "Serpent Stacks A8 - N - Star Piece": AdvData(106082009, "Serpent Stacks - Tail") # d quest
        }
    },
    "Sanctum": {
        "Elemental Shards": {
            "Sanctum A2 - Topaz Shard Hit": AdvData(99907021, "Sanctum - Earth Shard"),
            "Sanctum C2 - Sapphire Shard Hit": AdvData(99907221, "Sanctum - Water Shard"),
            "Sanctum C0 - Ruby Shard Hit": AdvData(99907201, "Sanctum - Fire Shard"),
            "Sanctum A0 - Diamond Shard Hit": AdvData(99907001, "Sanctum - Wind Shard")
        }
    },
    "Rolling Rocks": {
        "Big Bells": {
            "Rolling Rocks B0 - Big Bell Rung": AdvData(99908101, "Rolling Rocks - South-East")
        },
        "Ancient Keys": {
            "Rolling Rocks A0 - Ancient Key": AdvData(108000111, "Rolling Rocks - West"),
            "Rolling Rocks A1 - Ancient Key": AdvData(108011508, "Rolling Rocks - West")
        },
        "Topaz": {
            "Rolling Rocks A0 - Topaz": AdvData(108002205, "Rolling Rocks - West")  # Rq: topaz quest, 7 stars
        },
        "Obsidian": {
            "Rolling Rocks A1 - Obsidian": AdvData(108011803, "Rolling Rocks - West") # gopher gloves, 7 stars
        },
        "Star Pieces": {
            "Rolling Rocks A0 - Star Piece": AdvData(108000605, "Rolling Rocks - West"), # 7 stars, t quest
            "Rolling Rocks B0 - Star Piece": AdvData(108101107, "Rolling Rocks - North-East"), # g gloves
            "Rolling Rocks B1 - Star Piece": AdvData(108111107, "Rolling Rocks - South-East"), # Ancient Key x3
            "Rolling Rocks B0 - Big Bell Star Piece": AdvData(99908102, "Ancient Isle - Origin") # rolling big bell
        }
    },
    "Sunken island": {
        "Big Bells": {
            "Sunken Island B1 - Big Bell Rung": AdvData(99909111, "Sunken Island - Turtle")
        },
        "Ancient Keys": {
            "Sunken Island A0 - Ancient Key": AdvData(109001612, "Sunken Island - Turtle"),
            "Sunken Island B0 - Ancient Key": AdvData(109100305, "Sunken Island - Turtle")
        },
        "Sapphire": {
            "Sunken Island B0 - Sapphire": AdvData(109101706, "Sunken Island - Turtle")  # sapphire quest, 21 stars
        },
        "Obsidian": {
            "Sunken Island A0 - Obsidian": AdvData(109002010, "Sunken Island - Turtle") # frog flippers
        },
        "Star Pieces": {
            "Sunken Island A1 - Star Piece": AdvData(109011306, "Sunken Island - Turtle"), # ancient rune
            "Sunken Island B0 - Star Piece": AdvData(109101704, "Sunken Island - Turtle"), # 21 stars, s quest
            "Sunken Island B1 - Big Bell Star Piece": AdvData(99909112, "Ancient Isle - Origin")  # sunken big bell
        }
    },
    "Aggro Crag": {
        "Big Bells": {
            "Aggro Crag A1 - Big Bell Rung": AdvData(99910011, "Aggro Crag - East")  # Ancient Rune Stone
        },
        "Ancient Keys": {
            "Aggro Crag B0 - W - Ancient Key": AdvData(110100711, "Aggro Crag - East"),
            "Aggro Crag B0 - E - Ancient Key": AdvData(110101205, "Aggro Crag - East")
        },
        "Ruby": {
            "Aggro Crag B1 - Ruby": AdvData(110110511, "Aggro Crag - East")  # ruby quest, 35 stars
        },
        "Obsidian": {
            "Aggro Crag B0 - Obsidian": AdvData(110100205, "Aggro Crag - North-West")
        },
        "Star Pieces": {
            "Aggro Crag A1 - Star Piece": AdvData(110010409, "Aggro Crag - South-West"), # ancient key x3
            "Aggro Crag B1 - Star Piece": AdvData(110111511, "Aggro Crag - East"), # 35 star, r quest
            "Aggro Crag A1 - Big Bell Star Piece": AdvData(99910012, "Ancient Isle - Origin")  # aggro big bell
        }
    },
    "Sea Nunatak": {
        "Big Bells": {
            "Sea Nunatak A1 - Big Bell Rung": AdvData(99911011, "Sea Nunatak - Turtle")
        },
        "Ancient Keys": {
            "Sea Nunatak A1 - Ancient Key": AdvData(111011905, "Sea Nunatak - Turtle"), # ancient rune
            "Sea Nunatak B1 - Ancient Key": AdvData(111110806, "Sea Nunatak - Turtle")
        },
        "Diamond": {
            "Sea Nunatak B0 - Diamond": AdvData(111101003, "Sea Nunatak - Turtle")  # diamond quest complete
        },
        "Obsidian": {
            "Sea Nunatak B1 - Obsidian": AdvData(111111705, "Sea Nunatak - Turtle")  # diamond quest
        },
        "Star Pieces": {
            "Sea Nunatak A0 - Star Piece": AdvData(111001310, "Sea Nunatak - Turtle"), # ancient rune
            "Sea Nunatak B0 - Star Piece": AdvData(111101903, "Sea Nunatak - Turtle"), # 49 stars, d quest
            "Sea Nunatak A1 - Big Bell Star Piece": AdvData(99911012, "Ancient Isle - Origin")  # nunatak big bell
        }
    },
    "Star Tropic": {
        "Ancient Keys": {
            "Star Tropic A1 - Ancient Key": AdvData(113010608, "Star Tropic - Treasure Shore")  # ancient rune
        },
        "Topaz": {
            "Star Tropic A1 - Topaz": AdvData(113011205, "Star Tropic - Treasure Shore")  # all legendaries
        },
        "Sapphire": {
            "Star Tropic A1 - Sapphire": AdvData(113011305, "Star Tropic - Treasure Shore")  # all legendaries
        },
        "Ruby": {
            "Star Tropic A1 - Ruby": AdvData(113011304, "Star Tropic - Treasure Shore")  # all legendaries
        },
        "Diamond": {
            "Star Tropic A1 - Diamond": AdvData(113011204, "Star Tropic - Treasure Shore")  # all legendaries
        },
        "Star Pieces": {
            "Star Tropic A0 - Star Piece": AdvData(113001911, "Star Tropic - West"),
            "Star Tropic A1 - Star Piece 1": AdvData(113010803, "Star Tropic - Treasure Shore"), # g gloves
            "Star Tropic A1 - Star Piece 2": AdvData(113010905, "Star Tropic - Treasure Shore"), # g gloves, s shirt,
            "Star Tropic A1 - Star Piece 3": AdvData(113011003, "Star Tropic - Treasure Shore"), # g gloves, s shirt, f flippers
            "Star Tropic A1 - Star Piece 4": AdvData(113011105, "Star Tropic - Treasure Shore"), # g gloves, s shirt, f flippers, k cloak
            "Star Tropic B0 - S - Star Piece": AdvData(113100508, "Star Tropic - Star Pocket"),
            "Star Tropic B0 - N - Star Piece": AdvData(113100904, "Star Tropic - West")  # o rune
        }
    },
    "Locked Key": {
        "Rune Stones": {
            "Locked Key A0 - Ancient Rune Stone": AdvData(112012104, "Locked Key - Turtle")
        },
        "Star Pieces": {
            "Locked Key A0 - Star Piece": AdvData(112012012, "Locked Key - Turtle")
        }
    },
    "Eastern Shoal": {
        "Star Viewing Orb": {
            "Eastern Shoal A0 - Star Viewing Orb": AdvData(114001209, "Eastern Shoal - North-West")
        },
        "Star Pieces": {
            "Eastern Shoal A0 - Star Piece": AdvData(114001711, "Eastern Shoal - North-West") # f flippers
        }
    },
    "Lost Landing": {
        "Obsidian": {
            "Lost Landing A1 - Obsidian": AdvData(115011106, "Lost Landing - West")  # Ancient Key
        },
        "Star Pieces": {
            "Lost Landing B1 - Star Piece": AdvData(115111209, "Lost Landing - Turtle")
        }
    },
    "Beast Ridge": {
        "Phoenix Flute": {
            "Beast Ridge A0 - Phoenix Flute": AdvData(116111207, "Beast Ridge - Phoenix")
        }
    }
}

# Mysterious Update Items
_mysterious_locations: dict[str, dict[str, dict[str, AdvData]]] = {
    "Stony Cliffs": {
        "Pyramidions": {
            "Stony Cliffs D0 Serpent Secret - Pyramidion": AdvData(101301908, "Stony Cliffs - Giant Wheel"),
            "Stony Cliffs D1 Serpent Secret - Pyramidion": AdvData(101310206, "Stony Cliffs - God Altar")
        }
    },
    "Tidal Reef": {
        "Pyramidions": {
            "Tidal Reef A3 Serpent Secret - Pyramidion": AdvData(103031008, "Tidal Reef - South-West")
        }
    },
    "Raging Volcano": {
        "Obsidian": {
            "Raging Volcano D3 Serpent Secret - Obsidian": AdvData(104331811, "Raging Volcano - Below Hot Spring") # r quest, s shirt
        },
        "Pyramidions": {
            "Raging Volcano E3 Serpent Secret - Pyramidion": AdvData(104431712, "Raging Volcano - Below Hot Spring")
        }
    },
    "Frozen Spire": {
        "Pyramidions": {
            "Frozen Spire A1 Serpent Secret - Pyramidion": AdvData(105011708, "Frozen Spire - Post-Rune"),
            "Frozen Spire E3 Serpent Secret - Pyramidion": AdvData(105432204, "Frozen Spire - Post-Rune")
        }
    },
    "Serpent Stacks": {
        "Legendary Items": {
            "Serpent Stacks A5 - Serpent Circlet": AdvData(106051108, "Serpent Stacks - Serpent Lock") # 8 lock shards
        },
        "Serpent Lock Shards": {
            "Serpent Stacks A4 - Serpent Lock Shard": AdvData(106041904, "Serpent Stacks - Post-Rune"),
            "Serpent Stacks A5 - NE - Serpent Lock Shard": AdvData(106052104, "Serpent Stacks - Serpent Lock"),
            "Serpent Stacks A5 - SE - Serpent Lock Shard": AdvData(106052112, "Serpent Stacks - Serpent Lock"),
            "Serpent Stacks A5 - NW - Serpent Lock Shard": AdvData(106050207, "Serpent Stacks - Serpent Lock"),
            "Serpent Stacks A5 - SW - Serpent Lock Shard": AdvData(106050209, "Serpent Stacks - Serpent Lock"),
            "Serpent Stacks A6 - Serpent Lock Shard": AdvData(106060711, "Serpent Stacks - Core"),
            "Serpent Stacks A7 - Serpent Lock Shard": AdvData(106072006, "Serpent Stacks - Tail"),
            "Serpent Stacks A8 - Serpent Lock Shard": AdvData(106080508, "Serpent Stacks - Tail")
        },
        "Pyramidions": {
            "Serpent Stacks A2 Serpent Secret - NW - Pyramidion": AdvData(106021106, "Serpent Stacks - A2 Pyramidions"),
            "Serpent Stacks A2 Serpent Secret - SW - Pyramidion": AdvData(106021107, "Serpent Stacks - A2 Pyramidions"),
            "Serpent Stacks A2 Serpent Secret - NE - Pyramidion": AdvData(106021206, "Serpent Stacks - A2 Pyramidions"),
            "Serpent Stacks A2 Serpent Secret - SE - Pyramidion": AdvData(106021207, "Serpent Stacks - A2 Pyramidions"),
            "Serpent Stacks A5 Serpent Secret - Pyramidion": AdvData(106050709, "Serpent Stacks - Serpent Lock"),
            "Serpent Stacks A9 - Pyramidion": AdvData(106091508, "Serpent Stacks - Mysterious Map") # wind elementals
        }
    },
    "Sanctum": {
        "Pyramidions": {
            "Sanctum A1 Serpent Secret - Pyramidion": AdvData(107011709, "Sanctum - Turtle"), # a lot of keys to unlock sanctum
            "Sanctum C1 Serpent Secret - Pyramidion": AdvData(107210609, "Sanctum - Turtle") # a lot of keys to unlock sanctum
        }
    },
    "Rolling Rocks": {
        "Pyramidions": {
            "Rolling Rocks A0 Serpent Secret - Pyramidion": AdvData(108002009, "Rolling Rocks - West"),
            "Rolling Rocks B1 Serpent Secret - Pyramidion": AdvData(108110804, "Rolling Rocks - South-East")
        }
    },
    "Sunken Island": {
        "Ancient Keys": {
            "Sunken Island A1 Serpent Secret - Ancient Key": AdvData(109011005, "Sunken Island - Turtle")
        },
        "Pyramidions": {
            "Sunken Island B0 Serpent Secret - Pyramidion": AdvData(109101007, "Sunken Island - Turtle")
        }
    },
    "Aggro Crag": {
        "Obsidian": {
            "Aggro Crag A0 Serpent Secret - Obsidian": AdvData(110001807, "Aggro Crag - North-West")
        },
        "Pyramidions": {
            "Aggro Crag B1 Serpent Secret - Pyramidion": AdvData(110111308, "Aggro Crag - East")
        }
    },
    "Sea Nunatak": {
        "Obsidian": {
            "Sea Nunatak A1 Serpent Secret - Obsidian": AdvData(111012008, "Sea Nunatak - Turtle")
        },
        "Pyramidions": {
            "Sea Nunatak B0 Serpent Secret - Pyramidion": AdvData(111101409, "Sea Nunatak - Turtle")
        }
    },
    "Star Tropic": {
        "Obsidian": {
            "Star Tropic A1 Serpent Secret - Obsidian": AdvData(113010808, "Star Tropic - Treasure Shore")
        }
    },
    "Eastern Shoal": {
        "Pyramidions": {
            "Eastern Shoal A0 - Pattern Puzzle Pyramidion": AdvData(114001305, "Eastern Shoal - North-West"), # Visit Stone A3
            "Eastern Shoal A1 - Pyramidion": AdvData(114012010, "Eastern Shoal - South"), # Yes, this is possible without flippers.
            "Eastern Shoal A1 - Pattern Puzzle Pyramidion": AdvData(114011604, "Eastern Shoal - South"), # Visit Water E2
            "Eastern Shoal B0 - Pyramidion": AdvData(114101803, "Eastern Shoal - North-East"),
            "Eastern Shoal B0 - Pattern Puzzle Pyramidion": AdvData(114100708, "Eastern Shoal - North-East"), # hint in wind B0
            "Eastern Shoal B1 - Pyramidion": AdvData(114110312, "Eastern Shoal - South"), # All elementals, f flippers
            "Eastern Shoal B1 - Pattern Puzzle Pyramidion": AdvData(114110605, "Eastern Shoal - South") # All elementals, f flippers, hint in Fire B0
        }
    },
    "Forgotten Lagoon": {
        "Pyramidions": {
            "Forgotten Lagoon B0 Serpent Secret - Pyramidion": AdvData(117100709, "Forgotten Lagoon - North"),
            "Forgotten Lagoon B1 Serpent Secret - W - Pyramidion": AdvData(117110907, "Forgotten Lagoon - South"),
            "Forgotten Lagoon B1 Serpent Secret - C - Pyramidion": AdvData(117111407, "Forgotten Lagoon - South"),
            "Forgotten Lagoon B1 Serpent Secret - E - Pyramidion": AdvData(117111907, "Forgotten Lagoon - South")
        }
    }
}


_meteorite_locations: dict[str, dict[str, dict[str, AdvData]]] = {
    "Ancient Isle": {
        "Warp Patterns": {
            "Ancient Cavern B1 - Ancient Warp Pattern": AdvData(99918111, "Ancient Cavern - South")
        },
        "Meteorite": {
            "Ancient Isle A0 - Meteorite": AdvData(100000805, "Ancient Cavern - North")
        }
    },
    "Stony Cliffs": {
        "Warp Patterns": {
            "Stony Cliffs C2 - Earth Warp Pattern": AdvData(99901221, "Stony Cliffs - God Altar")
        }
    },
    "Tidal Reef": {
        "Warp Patterns": {
            "Tidal Reef B4 - Water Warp Pattern": AdvData(99903141, "Tidal Reef - Phoenix")
        }
    },
    "Raging Volcano": {
        "Warp Patterns": {
            "Raging Volcano C3 - Fire Warp Pattern": AdvData(99904231, "Raging Volcano - God Altar")
        }
    },
    "Frozen Spire": {
        "Warp Patterns": {
            "Frozen Spire B3 - Wind Warp Pattern": AdvData(99905131, "Frozen Spire")
        }
    },
    "Star Tropic": {
        "Warp Patterns": {
            "Warp ?? - Tropic Warp Pattern": AdvData(99920001, "Warp Hub")
        },
        "Meteorite": {
            "Star Tropic B1 - Meteorite": AdvData(113110805, "Star Tropic - Meteorite")
        }
    },
    "Lost Landing": {
        "Warp Patterns": {
            "Lost Landing B1 - Lost Warp Pattern": AdvData(99915111, "Lost Landing - Staircase"),
            "Lost Landing A0 - Compass Warp Pattern": AdvData(99915001, "Lost Landing - Compass")
        },
        "Meteorite": {
            "Lost Landing A0 - Meteorite": AdvData(115001704, "Lost Landing - Compass")
        }
    },
    "Totem": {
        "Meteorite": {
            "Totem B0 - Meteorite": AdvData(119101606, "Totem")
        }
    }
}

# This one is only enabled if pyramidions are also enabled since it hard requires serpent circlet
# TODO: Phoenix egg randomization
_mysterious_meteorite_locations: dict[str, dict[str, dict[str, AdvData]]] = {
    "Forgotten Lagoon": {
        "Meteorite": {
            "Forgotten Lagoon A0 - Meteorite": AdvData(117000905, "Forgotten Lagoon - Meteorite")
        }
    }
}

_note_locations: dict[str, dict[str, dict[str, AdvData]]] = {
    "Stony Cliffs": {
        "Music Notes": {
            "Stony Cliffs B0 - Music Note": AdvData(101102012, "Stony Cliffs - Phoenix"), # ancient key
            "Stony Cliffs B2 - Music Note": AdvData(101121209, "Stony Cliffs - South Coast"), # topaz quest
            "Stony Cliffs B3 - Music Note": AdvData(101131011, "Stony Cliffs - South Coast"), # topaz rune
            "Stony Cliffs C1 - Music Note": AdvData(101211704, "Stony Cliffs - God Altar"), #
            "Stony Cliffs D1 - Music Note": AdvData(101310510, "Stony Cliffs - God Altar"), # topaz quest
            "Stony Cliffs D4 - Music Note": AdvData(101341907, "Stony Cliffs - South Coast") # topaz rune
        }
    },
    "Tidal Reef": {
        "Music Notes": {
            "Tidal Reef A2 - Music Note": AdvData(103021807, "Tidal Reef - God Altar"), # s rune | f flippers
            "Tidal Reef B0 - Music Note": AdvData(103100208, "Tidal Reef - North-West Low Tide"),
            "Tidal Reef C1 - Music Note": AdvData(103210611, "Tidal Reef - God Altar"),
            "Tidal Reef D1 - Music Note": AdvData(103312203, "Tidal Reef - East"), # s rune
            "Tidal Reef E0 - Music Note": AdvData(103401810, "Tidal Reef - East"), # s rune
            "Tidal Reef E2 - Music Note": AdvData(103421811, "Tidal Reef - East") # s rune
        }
    },
    "Raging Volcano": {
        "Music Notes": {
            "Raging Volcano A2 - Music Note": AdvData(104021110, "Raging Volcano - Turtle"),
            "Raging Volcano B0 - Music Note": AdvData(104101210, "Raging Volcano - Key Triplets"),
            "Raging Volcano B2 - Music Note": AdvData(104121512, "Raging Volcano - Lyre"),
            "Raging Volcano C3 - Music Note": AdvData(104231511, "Raging Volcano - Idol Room West"),
            "Raging Volcano D3 - Music Note": AdvData(104332209, "Raging Volcano - Below Hot Spring"),
            "Raging Volcano E1 - Music Note": AdvData(104412009, "Raging Volcano - Hot Spring"),
        }
    },
    "Frozen Spire": {
        "Music Notes": {
            "Frozen Spire A0 - Music Note": AdvData(105002010, "Frozen Spire - Post-Rune"),
            "Frozen Spire A2 - Music Note": AdvData(105021908, "Frozen Spire"),
            "Frozen Spire B1 - Music Note": AdvData(105110910, "Frozen Spire"),
            "Frozen Spire C3 - Music Note": AdvData(105230208, "Frozen Spire"), # itemless from C3 albatross
            "Frozen Spire D3 - Music Note": AdvData(105330512, "Frozen Spire - Post-Rune"), # d quest
            "Frozen Spire E3 - Music Note": AdvData(105430307, "Frozen Spire - Post-Rune")  # d rune
        }
    }
}

# TODO: Change some extra copies of progression items to filler when the filler pool is thin
# Soon to be deprecated (and stuffed into later sanities)
_miscellaneous_locations: dict[str, dict[str, dict[str, AdvData]]] = {
    "Ancient Isle": {
        "Big Doors": {
            "Ancient Isle B2 - Open Ancient Door": AdvData(100121002, "Sanctum - Turtle") # Placed in next region for logic
        }
    },
    "Stony Cliffs": {
        "Big Doors": {
            "Stone Dungeon C2 - Open Topaz Door": AdvData(102221002, "Stony Cliffs - North-West")
        },
        "Tablet Puzzle Clues": {
            "Stony Cliffs A1 - Tablet Puzzle Clue": AdvData(101011206, "Stony Cliffs - Phoenix"),
            "Stony Cliffs A3 - Tablet Puzzle Clue": AdvData(101030308, "Stony Cliffs - Tablet Slot"),
            "Stony Cliffs E1 - Tablet Puzzle Clue": AdvData(101411905, "Stony Cliffs - North-East"),

            "Stone Dungeon A3 - Tablet Puzzle Clue": AdvData(102031103, "Stone Dungeon - West Tunnels"),
            "Stone Dungeon E1 - Tablet Puzzle Clue": AdvData(102411706, "Stone Dungeon - Earth Chamber"),
            "Stone Dungeon E3 - Tablet Puzzle Clue": AdvData(102431410, "Stone Dungeon - South Tunnels")
        }
    },
    "Sanctum": {
        "Big Stones": {
            "Sanctum B1 - Elemental Stone": AdvData(107111107, "Sanctum - Peak")
        }
    },
    "Beast Ridge": {
        "Big Stones": {
            "Beast Ridge A1 - Big Bell Stone": AdvData(116121206, "Beast Ridge - Bellstone"),
        }
    }
}

_seashell_table: dict[str, dict[str, dict[str, AdvData]]] = {

#     # 24 checks
#     "Tidal Reef B2 - Shell":                             AdvData(109001, "Tidal Reef"),
#     "Tidal Reef C0 - Shell":                             AdvData(110034, "Tidal Reef"),
#     "Tidal Reef B0 - Shell":                             AdvData(113779, "Tidal Reef"),
#     "Tidal Reef B1 - Shell":                             AdvData(109727, "Tidal Reef"),
#     "Tidal Reef C1 - Shell":                             AdvData(109466, "Tidal Reef"),
#     "Tidal Reef C2 - Shell":                             AdvData(108836, "Tidal Reef"),
#     "Tidal Reef D2 - Shell":                             AdvData(109127, "Tidal Reef Post-Rune"), # s rune
#     "Tidal Reef A1 - Shell":                             AdvData(111286, "Tidal Reef"), # s rune
#     "Tidal Reef A0 - Shell":                             AdvData(111579, "Tidal Reef Post-Rune"), # s rune
#     "Tidal Reef A3 - Shell":                             AdvData(114803, "Tidal Reef"), # s rune
#     "Tidal Reef B3 - Shell":                             AdvData(110854, "Tidal Reef S"), # s rune
#     "Tidal Reef B4 - Shell":                             AdvData(126146, "Tidal Reef S"), # s rune
#     "Tidal Reef C4 - Shell":                             AdvData(126171, "Tidal Reef S"),
#     "Tidal Reef C3 - Shell":                             AdvData(108596, "Tidal Reef Post-Rune"), # s rune
#     "Tidal Reef D4 - Shell":                             AdvData(129544, "Tidal Reef Post-Rune"), # s rune
#     "Tidal Reef E4 - Shell":                             AdvData(125935, "Tidal Reef Post-Rune"), # s rune
#     "Tidal Reef E2 - Shell":                             AdvData(113315, "Tidal Reef Post-Rune"), # s rune
#     "Tidal Reef E1 - Shell":                             AdvData(113547, "Tidal Reef Post-Rune"), # s rune
#     "Tidal Reef E0 - Shell":                             AdvData(110713, "Tidal Reef Post-Rune"), # s rune
#     "Tidal Reef D3 - Shell":                             AdvData(113163, "Tidal Reef Post-Rune"), # s rune
#     "Tidal Reef A4 - Shell":                             AdvData(126066, "Tidal Reef S"), # f flippers
#     "Tidal Reef D1 - Shell":                             AdvData(109899, "Tidal Reef"), # f flippers
#     "Tidal Reef D0 - Shell":                             AdvData(110330, "Tidal Reef Post-Rune"), # f flippers
#     "Tidal Reef A2 - Shell":                             AdvData(112462, "Tidal Reef Post-Rune")  # f flippers

}

# 10 checks
_jellyfish_table: dict[str, dict[str, dict[str, AdvData]]] = {
    # "Topaz Sea - Jellyfish":                        AdvData(199005022, "Topaz Sea"),
    # "Diamond Sea - Jellyfish":                      AdvData(199004821, "Eastern Sea"),
    # "Obsidian Sea - Jellyfish":                     AdvData(199001727, "Obsidian Sea"),
    # "Sapphire Sea - Jellyfish":                     AdvData(199003403, "Sapphire Sea"),
    # "Ruby Sea - W - Jellyfish":                     AdvData(199004232, "Ruby Sea"),
    # "Ruby Sea - E - Jellyfish":                     AdvData(199006132, "Ruby Sea"),
    # "Beast Sea - W - Jellyfish":                    AdvData(199005311, "Beast Sea"),
    # "Beast Sea - E - Jellyfish":                    AdvData(199006512, "Beast Sea"),
    # "Lost Sea - Jellyfish":                         AdvData(199003331, "Lost Sea")  # "Northeast Sea - Jellyfish":                    AdvData(199006107, "Forgotten Sea"),
}

# 24 checks
_secrets_table: dict[str, dict[str, dict[str, AdvData]]] = {

    # "Ancient Isle A1 - Discover Secret":                 AdvData(101044, "Ancient Isle"),

    # "Stony Cliffs E1 - Discover Secret":                   AdvData(107724, "Stony Cliffs"),
    # "Stony Cliffs D4 - Discover Secret":                   AdvData(106792, "Stony Cliffs Post-Rune"),

    # "Rolling Rocks A0 - Discover Secret":                 AdvData(103790, "Rolling Rocks"),

    # "Sea Nunatak B0 - E - Discover Secret":             AdvData(123457, "Sea Nunatak - Turtle"),
    # "Sea Nunatak B0 - SE - Discover Secret":            AdvData(123426, "Sea Nunatak - Turtle"),
    # "Sea Nunatak B0 - CW - Discover Secret":            AdvData(123461, "Sea Nunatak - Turtle"),
    # "Sea Nunatak B0 - W - Discover Secret":             AdvData(123447, "Sea Nunatak - Turtle"),

    # "Eastern Shoal A0 - W - Discover Secret":               AdvData(104364, "Eastern Shoal - North-West"),
    # "Eastern Shoal A0 - E - Discover Secret":               AdvData(104321, "Eastern Shoal - North-West"),
    # "Eastern Shoal A0 - SE - Discover Secret":              AdvData(104322, "Eastern Shoal - North-West"),

    # "Aggro Crag B1 - Discover Secret":                   AdvData(122712, "Aggro Crag"),
    # "Aggro Crag A0 - W - Discover Secret":               AdvData(122517, "Aggro Crag"),
    # "Aggro Crag A0 - E - Discover Secret":               AdvData(122488, "Aggro Crag"),

    # "Sunken Island A0 - Discover Secret":                  AdvData(122982, "Sunken Island - Turtle"),

    # "Star Tropic A0 - Discover Secret":                  AdvData(103122, "Star Tropic"),

    # "Lost Landing B1 - CS - Discover Secret":               AdvData(128953, "Lost Landing"),
    # "Lost Landing B1 - W - Discover Secret":                AdvData(128951, "Lost Landing"),

    # "Raging Volcano C4 - Discover Secret":                    AdvData(118109, "Raging Volcano Post-Rune"),
    # "Raging Volcano C2 - Discover Secret":                    AdvData(115494, "Raging Volcano"),
    # "Raging Volcano E1 - Discover Secret":                    AdvData(118553, "Raging Volcano Post-Rune"),

    # "Frozen Spire A0 - Discover Secret":                    AdvData(120206, "Frozen Spire"),
    # "Frozen Spire A1 - Discover Secret":                    AdvData(120347, "Frozen Spire")  # "Frozen Spire D1 - Discover Secret":                    AdvData(121434, "Frozen Spire - Post-Rune"),

}

# Est. 101 extra checks here.
_locksanity_table: dict[str, dict[str, dict[str, AdvData]]] = {
    # "Ancient Isle B3 - Lock":                            AdvData(100221, "Ancient Isle"),
    # "Ancient Isle B2 - Lock":                            AdvData(101289, "Ancient Isle"),
    # "Ancient Isle A3 - Lock":                            AdvData(100548, "Ancient Isle"),
    # "Ancient Isle C2 - 3x Lock":                         AdvData(100436, "Ancient Isle"),
    # "Ancient Isle A1 - 3x Lock":                         AdvData(101049, "Ancient Isle"), # access o sea

    # "Stony Cliffs C2 - Lock":                              AdvData(107588, "Stony Cliffs"),
    # "Stony Cliffs E1 - 3x Lock":                           AdvData(107761, "Stony Cliffs"),
    # "Stony Cliffs B1 - Lock":                              AdvData(107044, "Stony Cliffs NW"), # t rune

    # "Tidal Reef B2 - Lock":                              AdvData(108972, "Tidal Reef"),
    # "Tidal Reef C1 - 3x Lock":                           AdvData(109439, "Tidal Reef"),
    # "Tidal Reef D3 - Lock":                              AdvData(113120, "Tidal Reef Post-Rune"), # s rune

    # "Raging Volcano E0 - 3x Lock (Fire)":                     AdvData(118309, "Raging Volcano NE"),
    # "Raging Volcano A3 - Lock":                               AdvData(116779, "Raging Volcano Post-Rune"),
    # "Raging Volcano D2 - Lock":                               AdvData(115819, "Raging Volcano"),
    # "Raging Volcano D2 - 3x Lock":                            AdvData(115799, "Raging Volcano"),

    # "Frozen Spire C3 - Lock":                               AdvData(120637, "Frozen Spire - Post-Rune"),
    # "Frozen Spire D3 - 3x Lock":                            AdvData(120553, "Frozen Spire"),
    # "Frozen Spire D1 - Lock":                               AdvData(121455, "Frozen Spire - Post-Rune"),
    # "Frozen Spire A0 - Lock (Wind)":                        AdvData(120220, "Frozen Spire"),

    # "Sanctum B2 - W - 3x Lock":                     AdvData(123943, "Sanctum - Turtle"),
    # "Sanctum B2 - E - 3x Lock":                     AdvData(123942, "Sanctum - Turtle"),
    # "Sanctum A1 - 3x Lock":                         AdvData(124157, "Sanctum - Turtle"),
    # "Sanctum C1 - 3x Lock":                         AdvData(124282, "Sanctum - Turtle"),

    # "Rolling Rocks B1 - 3x Lock":                         AdvData(104767, "Rolling Rocks - Post-Rune"),

    # "Sunken Island A1 - 3x Lock":                          AdvData(123081, "Sunken Island - Turtle"),

    # "Aggro Crag A1 - 3x Lock":                           AdvData(122917, "Aggro Crag"),

    # "Sea Nunatak A0 - 3x Lock":                         AdvData(123383, "Sea Nunatak - Turtle"),

    # "Locked Key A0 - 6x Lock":                          AdvData(104286, "Locked Key - Turtle"),

    # "Lost Landing A1 - Lock":                               AdvData(127286, "Lost Landing"),

    # "Ancient Isle C1 - Star Lock 1":                     AdvData(100984, "Ancient Isle"),

    # "Overworld - Star Lock 3":                      AdvData(108488, "Topaz Sea"),
    # "Overworld - Star Lock 15":                     AdvData(108494, "Topaz Sea"),
    # "Overworld - Star Lock 30":                     AdvData(108499, "Eastern Sea"),
    # "Overworld - Star Lock 45":                     AdvData(108516, "Obsidian Sea"),

    # "Stony Cliffs A1 - Star Lock 5":                       AdvData(107545, "Stony Cliffs NW"),
    # "Stony Cliffs C4 - Star Lock 15":                      AdvData(107259, "Stony Cliffs Post-Rune"),
    # "Stony Cliffs E3 - Star Lock 20":                      AdvData(106823, "Stony Cliffs Post-Rune"),
    # "Stone Dungeon A1 - Star Lock 20":              AdvData(101941, "Stony Cliffs Post-Rune"),

    # "Tidal Reef A2 - Star Lock 30":                      AdvData(112443, "Tidal Reef Post-Rune"),

    # "Rolling Rocks A0 - Star Lock 7":                     AdvData(103800, "Rolling Rocks"),
    # "Sunken Island B0 - Star Lock 21":                     AdvData(123144, "Sunken Island - Turtle"),
    # "Lost Landing B0 - Star Lock 30":                       AdvData(100181, "Lost Landing"),
    # "Aggro Crag B0 - Star Lock 35":                      AdvData(122670, "Aggro Crag"),
    # "Sea Nunatak B0 - Star Lock 49":                    AdvData(123481, "Sea Nunatak - Turtle"),

    # "Ancient Isle B1 - Ancient Rune Lock":               AdvData(100251, "Ancient Isle"),

    # "Stony Cliffs C0 - Topaz Rune Lock":                   AdvData(108053, "Stony Cliffs Post-Rune"), #post-rune is inclusive of rune lock checks
    # "Stony Cliffs C1 - Topaz Rune Lock":                   AdvData(107476, "Stony Cliffs Post-Rune"),
    # "Stony Cliffs E1 - Topaz Rune Lock":                   AdvData(107758, "Stony Cliffs Post-Rune"),
    # "Stony Cliffs E2 - Topaz Rune Lock":                   AdvData(107666, "Stony Cliffs Post-Rune"),
    # "Stony Cliffs E3 - Topaz Rune Lock":                   AdvData(106822, "Stony Cliffs Post-Rune"),
    # "Stony Cliffs C4 - Topaz Rune Lock":                   AdvData(107252, "Stony Cliffs Post-Rune"),

    # "Tidal Reef C0 - Sapphire Rune Lock":                AdvData(110023, "Tidal Reef Post-Rune"),
    # "Tidal Reef B2 - Sapphire Rune Lock":                AdvData(108971, "Tidal Reef Post-Rune"),
    # "Tidal Reef A0 - Sapphire Rune Lock":                AdvData(111572, "Tidal Reef Post-Rune"),
    # "Tidal Reef A3 - Sapphire Rune Lock":                AdvData(114802, "Tidal Reef Post-Rune"),
    # "Tidal Reef D2 - N - Sapphire Rune Lock":            AdvData(109109, "Tidal Reef Post-Rune"),
    # "Tidal Reef D2 - S - Sapphire Rune Lock":            AdvData(109106, "Tidal Reef Post-Rune"),
    # "Tidal Reef D0 - Sapphire Rune Lock":                AdvData(110316, "Tidal Reef Post-Rune"),
    # "Tidal Reef C3 - E - Sapphire Rune Lock":            AdvData(108592, "Tidal Reef Post-Rune"),
    # "Tidal Reef C3 - W - Sapphire Rune Lock":            AdvData(108593, "Tidal Reef Post-Rune"),
    # "Tidal Reef B3 - Sapphire Rune Lock":                AdvData(110851, "Tidal Reef Post-Rune"),

    # "Raging Volcano A1 - S - Ruby Rune Lock":                 AdvData(116434, "Raging Volcano Post-Rune"),
    # "Raging Volcano A1 - E - Ruby Rune Lock":                 AdvData(116436, "Raging Volcano Post-Rune"),
    # "Raging Volcano A2 - Ruby Rune Lock":                     AdvData(115237, "Raging Volcano Post-Rune"),
    # "Raging Volcano A3 - Ruby Rune Lock":                     AdvData(116778, "Raging Volcano Post-Rune"),
    # "Raging Volcano B2 - N - Ruby Rune Lock":                 AdvData(115374, "Raging Volcano Post-Rune"),
    # "Raging Volcano B2 - S - Ruby Rune Lock":                 AdvData(115375, "Raging Volcano Post-Rune"),
    # "Raging Volcano C0 - Ruby Rune Lock":                     AdvData(116200, "Raging Volcano Post-Rune"),
    # "Raging Volcano C1 - Ruby Rune Lock":                     AdvData(115702, "Raging Volcano Post-Rune"),
    # "Raging Volcano C3 - S - Ruby Rune Lock":                 AdvData(116304, "Raging Volcano Post-Rune"),
    # "Raging Volcano C3 - W - Ruby Rune Lock":                 AdvData(116302, "Raging Volcano Post-Rune"),
    # "Raging Volcano D1 - Ruby Rune Lock":                     AdvData(116005, "Raging Volcano Post-Rune"),
    # "Raging Volcano E0 - Ruby Rune Lock":                     AdvData(118316, "Raging Volcano Post-Rune"),

    # "Frozen Spire C3 - Diamond Rune Lock":                  AdvData(120636, "Frozen Spire - Post-Rune"),
    # "Frozen Spire D4 - Diamond Rune Lock":                  AdvData(122402, "Frozen Spire - Post-Rune"),
    # "Frozen Spire E3 - Diamond Rune Lock":                  AdvData(121758, "Frozen Spire - Post-Rune"),
    # "Frozen Spire E2 - W - Diamond Rune Lock":              AdvData(121659, "Frozen Spire - Post-Rune"),
    # "Frozen Spire E2 - E - Diamond Rune Lock":              AdvData(121666, "Frozen Spire - Post-Rune"),
    # "Frozen Spire E0 - Diamond Rune Lock":                  AdvData(120494, "Frozen Spire - Post-Rune"),
    # "Frozen Spire D1 - Diamond Rune Lock":                  AdvData(121454, "Frozen Spire - Post-Rune"),
    # "Frozen Spire C2 - Diamond Rune Lock":                  AdvData(121372, "Frozen Spire - Post-Rune"),
    # "Frozen Spire C1 - Diamond Rune Lock":                  AdvData(121260, "Frozen Spire - Post-Rune"),
    # "Frozen Spire B1 - Diamond Rune Lock":                  AdvData(120915, "Frozen Spire - Post-Rune"),
    # "Frozen Spire B3 - Diamond Rune Lock":                  AdvData(121098, "Frozen Spire - Post-Rune"),
    # "Frozen Spire A2 - Diamond Rune Lock":                  AdvData(120736, "Frozen Spire - Post-Rune"),

    # "Serpent Stacks A2 - Elemental Rune Lock":             AdvData(104819, "Serpent Stacks"),
    # "Serpent Stacks A1 - N - Obsidian Rune Lock":          AdvData(125703, "Serpent Stacks - Post-Rune"),
    # "Serpent Stacks A1 - W - Obsidian Rune Lock":          AdvData(125701, "Serpent Stacks - Post-Rune"),
    # "Serpent Stacks A1 - E - Obsidian Rune Lock":          AdvData(125689, "Serpent Stacks - Post-Rune"),
    # "Serpent Stacks A3 - Obsidian Rune Lock":              AdvData(103366, "Serpent Stacks - Post-Rune"),

    # "Rolling Rocks A1 - Ancient Rune Lock":               AdvData(104495, "Rolling Rocks - Post-Rune"),
    # "Rolling Rocks B0 - Ancient Rune Lock":               AdvData(104912, "Rolling Rocks - Post-Rune"),

    # "Sunken Island A0 - Ancient Rune Lock":                AdvData(123006, "Sunken Island - Turtle"),
    # "Sunken Island B1 - Ancient Rune Lock":                AdvData(123252, "Sunken Island - Turtle"),

    # "Aggro Crag B1 - Ancient Rune Lock":                 AdvData(122860, "Aggro Crag"),
    # "Aggro Crag A1 - Ancient Rune Lock":                 AdvData(122919, "Aggro Crag"),

    # "Sea Nunatak B0 - Ancient Rune Lock":               AdvData(123480, "Sea Nunatak - Turtle"),

    # "Locked Key A0 - Ancient Rune Lock":                AdvData(104284, "Locked Key - Turtle"),

    # "Star Tropic A1 - Ancient Rune Lock":                AdvData(104457, "Star Tropic"),
    # "Star Tropic B0 - Ancient Rune Lock":                AdvData(104247, "Star Tropic"),
    # "Star Tropic B0 - Obsidian Rune Lock":               AdvData(104246, "Star Tropic"),

    # "Eastern Shoal A0 - Ancient Rune Lock":                 AdvData(104388, "Eastern Shoal - North-West")  #
}

_snakesanity_locations: dict[str, dict[str, dict[str, AdvData]]] = { # TODO: Overworld ID
    "Overworld": {
        "Damsnakes": {
            "Sapphire Sea - Damsnake":          AdvData(199112016, "Sapphire Sea"),
            "Lost Sea - Damsnake":              AdvData(199112227, "Lost Sea"),
            "Beast Sea - Damsnake":             AdvData(199114914, "Beast Sea"),
            "Forgotten Sea - Damsnake":         AdvData(199115007, "Forgotten Sea")
        }
    },
    "Ancient Isle": {
        "Snakeblocks": {
            "Ancient Isle A1 - Snakeblock": AdvData(100011210, "Ancient Isle - West"),
            "Ancient Isle A3 - Snakeblock": AdvData(100031004, "Ancient Isle - Origin"),
            "Ancient Isle B2 - W - Snakeblock": AdvData(100120208, "Ancient Isle - Origin"),
            "Ancient Isle B2 - E - Snakeblock": AdvData(100122109, "Ancient Isle - Origin"),
            "Ancient Isle B3 - Snakeblock": AdvData(100131205, "Ancient Isle - Origin"),
            "Ancient Isle C2 - W - Snakeblock": AdvData(100221011, "Ancient Isle - Origin"),
            "Ancient Isle C2 - S - Snakeblock": AdvData(100221411, "Ancient Isle - Origin"),
            "Ancient Isle C2 - E - Snakeblock": AdvData(100221808, "Ancient Isle - Origin"),
            "Ancient Isle C3 - Snakeblock": AdvData(100230504, "Ancient Isle - Origin")
        }
    },
    "Stony Cliffs": {
        "Snakeblocks": {
            "Stony Cliffs A0 - Snakeblock": AdvData(101001612, "Stony Cliffs - Phoenix"),
            "Stony Cliffs A2 - N - Snakeblock": AdvData(101022203, "Stony Cliffs - Phoenix"),
            "Stony Cliffs A2 - S - Snakeblock": AdvData(101022204, "Stony Cliffs - Tablet Slot"),
            "Stony Cliffs A3 - Snakeblock": AdvData(101032012, "Stony Cliffs - Tablet Slot"),
            "Stony Cliffs A4 - W - Snakeblock": AdvData(101040503, "Stony Cliffs - Tablet Slot"),
            "Stony Cliffs A4 - E - Snakeblock": AdvData(101042209, "Stony Cliffs - South Star Stone"), # g gloves
            "Stony Cliffs B0 - Snakeblock": AdvData(101101607, "Stony Cliffs - Phoenix"), # Ancient Key
            "Stony Cliffs B1 - W - Snakeblock": AdvData(101111504, "Stony Cliffs - Phoenix"), # Ancient Key
            "Stony Cliffs B1 - E - Snakeblock": AdvData(101112206, "Stony Cliffs - Phoenix"), # Entrance from Stone Dungeon
            "Stony Cliffs B2 - W - Snakeblock": AdvData(101121012, "Stony Cliffs - South Coast"),
            "Stony Cliffs B2 - E - Snakeblock": AdvData(101121412, "Stony Cliffs - South Coast"),
            "Stony Cliffs B3 - S - Snakeblock": AdvData(101130312, "Stony Cliffs - Tablet Slot"),
            "Stony Cliffs B3 - N - Snakeblock": AdvData(101130403, "Stony Cliffs - South Coast"),
            "Stony Cliffs B4 - Snakeblock": AdvData(101141110, "Stony Cliffs - South Star Stone"), # Earth Elementals
            "Stony Cliffs C1 - Snakeblock": AdvData(101211108, "Stony Cliffs - God Altar"), # Earth Elementals
            "Stony Cliffs C2 - Snakeblock": AdvData(101220811, "Stony Cliffs - South Coast"),
            "Stony Cliffs C4 - Snakeblock": AdvData(101240504, "Stony Cliffs - Windy Cliff"), # Earth | Wind Elementals
            "Stony Cliffs D1 - Snakeblock": AdvData(101310909, "Stony Cliffs - God Altar"), # Earth Elementals
            "Stony Cliffs D2 - Snakeblock": AdvData(101320409, "Stony Cliffs - God Altar"),
            "Stony Cliffs D3 - W - Snakeblock": AdvData(101331111, "Stony Cliffs - Windy Cliff"), # Earth | Wind Elementals
            "Stony Cliffs D3 - N - Snakeblock": AdvData(101331506, "Stony Cliffs - Windy Cliff"), # Earth & Wind Elementals
            "Stony Cliffs D3 - S - Snakeblock": AdvData(101331512, "Stony Cliffs - Windy Cliff"),
            "Stony Cliffs D4 - Snakeblock": AdvData(101340504, "Stony Cliffs - Windy Cliff"), # Earth | Wind Elementals
            "Stony Cliffs E0 - Snakeblock": AdvData(101400407, "Stony Cliffs - North-East"),
            "Stony Cliffs E1 - W - Snakeblock": AdvData(101410909, "Stony Cliffs - God Altar"),
            "Stony Cliffs E1 - E - Snakeblock": AdvData(101411107, "Stony Cliffs - God Altar"), # Entrance from Caverns
            "Stony Cliffs E4 - Snakeblock": AdvData(101440210, "Stony Cliffs - South Coast"),
            "Stone Dungeon B1 - Snakeblock": AdvData(102111111, "Stone Dungeon - West Tunnels"),
            "Stone Dungeon B2 - W - Snakeblock": AdvData(102120308, "Stone Dungeon - West Tunnels"),
            "Stone Dungeon B2 - N - Snakeblock": AdvData(102121107, "Stone Dungeon - West Tunnels"),
            "Stone Dungeon B2 - E - Snakeblock": AdvData(102121509, "Stone Dungeon - Vault Door"),
            "Stone Dungeon C1 - Snakeblock": AdvData(102211307, "Stone Dungeon - Gopher Vault"), # Gopher Gloves
            "Stone Dungeon C3 - Snakeblock": AdvData(102231206, "Stone Dungeon - Vault Door"),
            "Stone Dungeon C4 - Snakeblock": AdvData(102241306, "Stone Dungeon - South Tunnels"), # Earth Elementals
            "Stone Dungeon D1 - W - Snakeblock": AdvData(102311011, "Stone Dungeon - Vault Door"),
            "Stone Dungeon D1 - N - Snakeblock": AdvData(102311606, "Stone Dungeon - Below Xylophone"),
            "Stone Dungeon D1 - S - Snakeblock": AdvData(102311607, "Stone Dungeon - Vault Door"),
            "Stone Dungeon D1 - E - Snakeblock": AdvData(102312108, "Stone Dungeon - Vault Door"), # Entrance from Xylophone Room
            "Stone Dungeon D2 - W - Snakeblock": AdvData(102320710, "Stone Dungeon - Vault Door"),
            "Stone Dungeon D2 - CW - Snakeblock": AdvData(102321208, "Stone Dungeon - Vault Door"),
            "Stone Dungeon D2 - CE - Snakeblock": AdvData(102321508, "Stone Dungeon - Vault Door"),
            "Stone Dungeon D2 - E - Snakeblock": AdvData(102322007, "Stone Dungeon - Vault Door"),
            "Stone Dungeon E1 - Snakeblock": AdvData(102411106, "Stone Dungeon - Earth Chamber"), # East Cavern Entrance
            "Stone Dungeon E2 - Snakeblock": AdvData(102420607, "Stone Dungeon - Earth Chamber")
        }
    },
    "Tidal Reef": {
        "Snakeblocks": {
            "Tidal Reef A0 - W - Snakeblock": AdvData(103001408, "Tidal Reef - North-West"),
            "Tidal Reef A0 - S - Snakeblock": AdvData(103001609, "Tidal Reef - God Altar"), # f flippers
            "Tidal Reef A2 - Snakeblock": AdvData(103021406, "Tidal Reef - West Star Stone"),
            "Tidal Reef A3 - Snakeblock": AdvData(103031004, "Tidal Reef - West Star Stone"),
            "Tidal Reef B0 - W -Snakeblock": AdvData(103100107, "Tidal Reef - North-West"),
            "Tidal Reef B0 - C - Snakeblock": AdvData(103100809, "Tidal Reef - God Altar"), # Water Elementals
            "Tidal Reef B0 - E - Snakeblock": AdvData(103101508, "Tidal Reef - God Altar"), # Water Elementals
            "Tidal Reef B1 - C - Snakeblock": AdvData(103111309, "Tidal Reef - God Altar"), # Water B1 Star Piece
            "Tidal Reef B1 - E - Snakeblock": AdvData(103111712, "Tidal Reef - God Altar"), # Water Elementals or Kite Cloak
            "Tidal Reef B2 - C - Snakeblock": AdvData(103121608, "Tidal Reef - God Altar"),
            "Tidal Reef B2 - N - Snakeblock": AdvData(103121905, "Tidal Reef - God Altar"),
            "Tidal Reef B3 - Snakeblock": AdvData(103131003, "Tidal Reef - God Altar"),
            "Tidal Reef B4 - Snakeblock": AdvData(103141906, "Tidal Reef - Phoenix"),
            "Tidal Reef C1 - W - Snakeblock": AdvData(103210210, "Tidal Reef - God Altar"),
            "Tidal Reef C1 - CW - Snakeblock": AdvData(103210808, "Tidal Reef - God Altar"),
            "Tidal Reef C1 - CE - Snakeblock": AdvData(103211508, "Tidal Reef - God Altar"),
            "Tidal Reef C1 - E - Snakeblock": AdvData(103211909, "Tidal Reef - God Altar"),
            "Tidal Reef C2 - W - Snakeblock": AdvData(103220108, "Tidal Reef - God Altar"),
            "Tidal Reef C2 - C - Snakeblock": AdvData(103221407, "Tidal Reef - God Altar"),
            "Tidal Reef C2 - E - Snakeblock": AdvData(103221608, "Tidal Reef - God Altar"),
            "Tidal Reef C2 - SE - Snakeblock": AdvData(103221711, "Tidal Reef - God Altar"),
            "Tidal Reef D0 - W - Snakeblock": AdvData(103300705, "Tidal Reef - God Altar"),
            "Tidal Reef D0 - E - Snakeblock": AdvData(103301507, "Tidal Reef - God Altar"), # God Altar to East Entrance
            "Tidal Reef D1 - Snakeblock": AdvData(103310612, "Tidal Reef - East"),
            "Tidal Reef D2 - W - Snakeblock": AdvData(103320107, "Tidal Reef - God Altar"),
            "Tidal Reef D2 - S - Snakeblock": AdvData(103321310, "Tidal Reef - Shell Puzzle"), # Frog Flippers or Water Elementals
            "Tidal Reef D2 - E - Snakeblock": AdvData(103322104, "Tidal Reef - Shell Puzzle"), # Frog Flippers or Water Elementals
            "Tidal Reef D3 - Snakeblock": AdvData(103331409, "Tidal Reef - Shell Puzzle"), # Water Elementals
            "Tidal Reef E1 - W - Snakeblock": AdvData(103410905, "Tidal Reef - East"), # Frog Flippers
            "Tidal Reef E1 - E - Snakeblock": AdvData(103412006, "Tidal Reef - East"), # Frog Flippers
            "Tidal Reef E2 - W - Snakeblock": AdvData(103420408, "Tidal Reef - East"),
            "Tidal Reef E2 - SW - Snakeblock": AdvData(103420611, "Tidal Reef - East"),
            "Tidal Reef E2 - NE - Snakeblock": AdvData(103421505, "Tidal Reef - East"),
            "Tidal Reef E2 - SE - Snakeblock": AdvData(103421610, "Tidal Reef - East"),
            "Tidal Reef E2 - E - Snakeblock": AdvData(103421908, "Tidal Reef - East"), # Water E2 Star Piece
            "Tidal Reef E3 - W - Snakeblock": AdvData(103430210, "Tidal Reef - East"),
            "Tidal Reef E3 - C - Snakeblock": AdvData(103430910, "Tidal Reef - East") # Earth & Water Elementals
        }
    },
    "Raging Volcano": {
        "Snakeblocks": {
            "Raging Volcano A0 - W - Snakeblock": AdvData(104001109, "Raging Volcano - North-West"),
            "Raging Volcano A0 - E - Snakeblock": AdvData(104001707, "Raging Volcano - North-West"),
            "Raging Volcano A1 - N - Snakeblock": AdvData(104011805, "Raging Volcano - North-West"),
            "Raging Volcano A1 - E - Snakeblock": AdvData(104012007, "Raging Volcano - Geyser Pass"),
            "Raging Volcano A3 - W - Snakeblock": AdvData(104031007, "Raging Volcano - Triple Ruby Pit"),
            "Raging Volcano A3 - S - Snakeblock": AdvData(104031611, "Raging Volcano - South Coast"),
            "Raging Volcano A3 - SE - Snakeblock": AdvData(104032111, "Raging Volcano - Lyre"),
            "Raging Volcano A3 - NE - Snakeblock": AdvData(104032206, "Raging Volcano - Lyre"),
            "Raging Volcano A4 - Snakeblock": AdvData(104041904, "Raging Volcano - South Coast"),
            "Raging Volcano B0 - Snakeblock": AdvData(104100208, "Raging Volcano - North-West Pass"),
            "Raging Volcano B1 - Snakeblock": AdvData(104111910, "Raging Volcano - God Altar"), # Salamander Shirt
            "Raging Volcano B2 - W - Snakeblock": AdvData(104120608, "Raging Volcano - Turtle"),
            "Raging Volcano B2 - S - Snakeblock": AdvData(104120711, "Raging Volcano - Lyre"),
            "Raging Volcano B2 - CW - Snakeblock": AdvData(104120809, "Raging Volcano - Turtle"),
            "Raging Volcano B2 - CE - Snakeblock": AdvData(104121208, "Raging Volcano - God Altar"),
            "Raging Volcano B2 - E - Snakeblock": AdvData(104121908, "Raging Volcano - God Altar"),
            "Raging Volcano B3 - W - Snakeblock": AdvData(104130109, "Raging Volcano - Lyre"), # Fire Elementals
            "Raging Volcano B3 - NW - Snakeblock": AdvData(104130405, "Raging Volcano - Lyre"), # Fire Elementals
            "Raging Volcano B3 - E - Snakeblock": AdvData(104131508, "Raging Volcano - Lyre"), # Fire Elementals
            "Raging Volcano B3 - SE - Snakeblock": AdvData(104132209, "Raging Volcano - Above Volcano"),
            "Raging Volcano B4 - W - Snakeblock": AdvData(104140708, "Raging Volcano - South Coast"), # Fire Elementals
            "Raging Volcano B4 - E - Snakeblock": AdvData(104141908, "Raging Volcano - South Coast"), # Fire Elementals
            "Raging Volcano C1 - Snakeblock": AdvData(104212007, "Raging Volcano - God Altar"),
            "Raging Volcano C2 - N - Snakeblock": AdvData(104221105, "Raging Volcano - God Altar"),
            "Raging Volcano C2 - NE - Snakeblock": AdvData(104221805, "Raging Volcano - God Altar"),
            "Raging Volcano C2 - E - Snakeblock": AdvData(104222110, "Raging Volcano - God Altar"),
            "Raging Volcano C3 - W - Snakeblock": AdvData(104230206, "Raging Volcano - Lyre"),
            "Raging Volcano C3 - N - Snakeblock": AdvData(104230803, "Raging Volcano - God Altar"), # Fire Elementals
            "Raging Volcano C4 - S - Snakeblock": AdvData(104241408, "Raging Volcano - Above Volcano"),
            "Raging Volcano C4 - N - Snakeblock": AdvData(104241703, "Raging Volcano - Above Volcano"),
            "Raging Volcano D1 - W - Snakeblock": AdvData(104310708, "Raging Volcano - God Altar"),
            "Raging Volcano D1 - SW - Snakeblock": AdvData(104310711, "Raging Volcano - God Altar"), # Ancient Key x3
            "Raging Volcano D1 - C - Snakeblock": AdvData(104311511, "Raging Volcano - God Altar"), # Ruby Rune
            "Raging Volcano D1 - NE - Snakeblock": AdvData(104311906, "Raging Volcano - God Altar"), # Entrance from Phoenix or Fire Elementals
            "Raging Volcano D1 - SE - Snakeblock": AdvData(104312112, "Raging Volcano - Hot Spring"), # Salamander Shirt
            "Raging Volcano D2 - W - Snakeblock": AdvData(104320707, "Raging Volcano - God Altar"),
            "Raging Volcano D2 - C - Snakeblock": AdvData(104321511, "Raging Volcano - God Altar"),
            "Raging Volcano D2 - NE - Snakeblock": AdvData(104322006, "Raging Volcano - God Altar"),
            "Raging Volcano D2 - SE - Snakeblock": AdvData(104322012, "Raging Volcano - Below Hot Spring"),
            "Raging Volcano D3 - W - Snakeblock": AdvData(104330107, "Raging Volcano - Idol Room West"), # Salamander Shirt
            "Raging Volcano D3 - SW - Snakeblock": AdvData(104330310, "Raging Volcano - Below Hot Spring"), # Fire Elementals
            "Raging Volcano D3 - E - Snakeblock": AdvData(104331904, "Raging Volcano - Below Hot Spring"), # Fire Elementals
            "Raging Volcano D4 - W - Snakeblock": AdvData(104340508, "Raging Volcano - Idol Room West"),
            "Raging Volcano D4 - E - Snakeblock": AdvData(104342008, "Raging Volcano - Below Hot Spring"),
            "Raging Volcano E3 - W - Snakeblock": AdvData(104430508, "Raging Volcano - Below Hot Spring"), # Fire and Water Elementals
            "Raging Volcano E3 - CW - Snakeblock": AdvData(104430608, "Raging Volcano - Below Hot Spring"), # Fire and Water Elementals
            "Raging Volcano E3 - S - Snakeblock": AdvData(104431112, "Raging Volcano - Below Hot Spring"), # Fire and Water Elementals
            "Raging Volcano E4 - W - Snakeblock": AdvData(104440208, "Raging Volcano - Below Hot Spring"),
            "Raging Volcano E4 - N - Snakeblock": AdvData(104441103, "Raging Volcano - Below Hot Spring"),
            "Raging Volcano E4 - NE - Snakeblock": AdvData(104441203, "Raging Volcano - South Coast")
        }
    },
    "Frozen Spire": {
        "Snakeblocks": {
            "Frozen Spire A2 - SW - Snakeblock": AdvData(105021312, "Frozen Spire"),
            "Frozen Spire A2 - SE - Snakeblock": AdvData(105021612, "Frozen Spire"), # Wind Elementals
            "Frozen Spire A3 - Snakeblock": AdvData(105030711, "Frozen Spire"),
            "Frozen Spire B0 - W - Snakeblock": AdvData(105101111, "Frozen Spire - Post-Rune"),
            "Frozen Spire B0 - E - Snakeblock": AdvData(105101610, "Frozen Spire - Post-Rune"),
            "Frozen Spire B1 - Snakeblock": AdvData(105111911, "Frozen Spire"), # Wind Elementals
            "Frozen Spire B2 - SW - Snakeblock": AdvData(105120412, "Frozen Spire"), # Wind Elementals
            "Frozen Spire B2 - E - Snakeblock": AdvData(105121608, "Frozen Spire"),
            "Frozen Spire B3 - SW - Snakeblock": AdvData(105130611, "Frozen Spire"),
            "Frozen Spire B3 - NE - Snakeblock": AdvData(105131605, "Frozen Spire"), # Kite Cloak
            "Frozen Spire B3 - CE - Snakeblock": AdvData(105131606, "Frozen Spire"), # Kite Cloak
            "Frozen Spire B4 - Snakeblock": AdvData(105140905, "Frozen Spire - Post-Rune"), # Wind Elementals
            "Frozen Spire C0 - Snakeblock": AdvData(105200206, "Frozen Spire - Post-Rune"),
            "Frozen Spire C1 - Snakeblock": AdvData(105210604, "Frozen Spire - Post-Rune"),
            "Frozen Spire C2 - Snakeblock": AdvData(105220706, "Frozen Spire"), # Collect Ancient Key C2
            "Frozen Spire C4 - N - Snakeblock": AdvData(105240804, "Frozen Spire"),
            "Frozen Spire C4 - C - Snakeblock": AdvData(105241108, "Frozen Spire"),
            "Frozen Spire C4 - E - Snakeblock": AdvData(105241908, "Frozen Spire"),
            "Frozen Spire D2 - SW - Snakeblock": AdvData(105320509, "Frozen Spire"),
            "Frozen Spire D2 - SE - Snakeblock": AdvData(105322012, "Frozen Spire"),
            "Frozen Spire D4 - Snakeblock": AdvData(105341909, "Frozen Spire"), # Ancient Key x3
            "Frozen Spire E1 - W - Snakeblock": AdvData(105410709, "Frozen Spire - Post-Rune"), # Fire Elementals
            "Frozen Spire E1 - C - Snakeblock": AdvData(105412010, "Frozen Spire - Post-Rune"), # Fire Elementals
            "Frozen Spire E1 - E - Snakeblock": AdvData(105412110, "Frozen Spire - Post-Rune"),
            "Frozen Spire E3 - Snakeblock": AdvData(105430406, "Frozen Spire - Post-Rune"), # Wind Elementals
            "Frozen Spire E4 - Snakeblock": AdvData(105440904, "Frozen Spire - Post-Rune") # Wind Elementals
        }
    },
    "Serpent Stacks": {
        "Snakeblocks": {
            # "Serpent Stacks A0 - Snakeblock": AdvData(106001009, "Serpent Stacks - ???"), # Beavis' Snakeblock
            "Serpent Stacks A1 - W - Snakeblock": AdvData(106010612, "Serpent Stacks - Head"),
            "Serpent Stacks A1 - C - Snakeblock": AdvData(106011108, "Serpent Stacks - Head"), # Obsidian Rune Stone
            "Serpent Stacks A1 - CE - Snakeblock": AdvData(106011410, "Serpent Stacks - Head"), # Obsidian Rune Stone
            "Serpent Stacks A1 - E - Snakeblock": AdvData(106011911, "Serpent Stacks - Head"), # Shadow Elementals
            "Serpent Stacks A6 - NW - Snakeblock": AdvData(106060906, "Serpent Stacks - Core"), # Kite Cloak or Shadow + Water Elementals
            "Serpent Stacks A6 - SW - Snakeblock": AdvData(106060907, "Serpent Stacks - Core"), # Kite Cloak or Shadow + Water Elementals
            "Serpent Stacks A6 - C - Snakeblock": AdvData(106061108, "Serpent Stacks - Core"),
            "Serpent Stacks A6 - E - Snakeblock": AdvData(106061609, "Serpent Stacks - Core"), # Kite Cloak or Shadow + Water Elementals
            "Serpent Stacks A8 - E - Snakeblock": AdvData(106082108, "Serpent Stacks - Tail")
        }
    },
    "Sanctum": {
        "Snakeblocks": {
            "Sanctum A0 - W - Snakeblock":  AdvData(107000109, "Sanctum - Wind Shard"),
            "Sanctum A0 - CW - Snakeblock": AdvData(107000909, "Sanctum - Wind Shard"),
            "Sanctum A0 - CE - Snakeblock": AdvData(107001110, "Sanctum - Wind Shard"),
            "Sanctum A0 - E - Snakeblock": AdvData(107002012, "Sanctum - Wind Shard"),
            "Sanctum A1 - Snakeblock": AdvData(107011907, "Sanctum - Turtle"),
            "Sanctum A2 - W - Snakeblock": AdvData(107020507, "Sanctum - Earth Shard"),
            "Sanctum A2 - C - Snakeblock": AdvData(107020808, "Sanctum - Earth Shard"),
            "Sanctum A2 - S - Snakeblock": AdvData(107021112, "Sanctum - Earth Shard"),
            "Sanctum C0 - W - Snakeblock": AdvData(107200612, "Sanctum - Fire Shard"),
            "Sanctum C0 - CSW - Snakeblock": AdvData(107200909, "Sanctum - Fire Shard"),
            "Sanctum C0 - CN - Snakeblock": AdvData(107201007, "Sanctum - Fire Shard"),
            "Sanctum C0 - CNW - Snakeblock": AdvData(107201406, "Sanctum - Fire Shard"),
            "Sanctum C0 - E - Snakeblock": AdvData(107201711, "Sanctum - Fire Shard"),
            "Sanctum C1 - Snakeblock": AdvData(107210407, "Sanctum - Turtle"),
            "Sanctum C2 - W - Snakeblock": AdvData(107220906, "Sanctum - Water Shard"),
            "Sanctum C2 - E - Snakeblock": AdvData(107221608, "Sanctum - Water Shard")
        }
    },
    "Rolling Rocks": {
        "Snakeblocks": {
            "Rolling Rocks B0 - Snakeblock": AdvData(108101611, "Rolling Rocks - North-East") # Ancient Rune Stone
        }
    },
    "Aggro Crag": {
        "Snakeblocks": {
            "Aggro Crag B0 - W - Snakeblock": AdvData(110100609, "Aggro Crag - North-West"),
            "Aggro Crag B0 - S - Snakeblock": AdvData(110100710, "Aggro Crag - East"),
            "Aggro Crag B1 - W - Snakeblock": AdvData(110110110, "Aggro Crag - South-West"), # Ancient Rune Stone
            "Aggro Crag B1 - E - Snakeblock": AdvData(110111906, "Aggro Crag - East") # 35 Star Pieces
        }
    },
    "Sea Nunatak": {
        "Snakeblocks": {
            "Sea Nunatak A1 - Snakeblock": AdvData(111011807, "Sea Nunatak - Turtle") # Share Logic with A1 Ancient Key
        }
    },
    "Locked Key": {
        "Snakeblocks": {
            "Locked Key A0 - W - Snakeblock": AdvData(112011010, "Locked Key - Turtle"), # Ancient Key x6
            "Locked Key A0 - E - Snakeblock": AdvData(112011309, "Locked Key - Turtle") # Ancient Key x6
        }
    },
    "Star Tropic": {
        "Snakeblocks": {
            "Star Tropic A0 - W - Snakeblock": AdvData(113001410, "Star Tropic - West"),
            "Star Tropic A0 - C - Snakeblock": AdvData(113001710, "Star Tropic - West"),
            "Star Tropic A0 - E - Snakeblock": AdvData(113002011, "Star Tropic - West"),
            "Star Tropic B0 - N - Snakeblock": AdvData(113100306, "Star Tropic - West"),
            "Star Tropic B0 - S - Snakeblock": AdvData(113100410, "Star Tropic - West")
        }
    },
    "Eastern Shoal": {
        "Snakeblocks": {
            "Eastern Shoal A0 - Snakeblock": AdvData(114001307, "Eastern Shoal - North-West") # Kite Cloak
        }
    },
    "Lost Landing": {
        "Snakeblocks": {
            "Lost Landing B1 - Snakeblock": AdvData(115111306, "Lost Landing - Staircase")
        }
    }
}

_mysterious_snakesanity_locations: dict[str, dict[str, dict[str, AdvData]]] = {
    "Tidal Reef": {
        "Snakeblocks": {
            "Tidal Reef A3 Serpent Secret - W - Snakeblock": AdvData(103030409, "Tidal Reef - South-West"), # Serpent Circlet
            "Tidal Reef A3 Serpent Secret - CW - Snakeblock": AdvData(103030708, "Tidal Reef - South-West"), # Serpent Circlet
            "Tidal Reef A3 Serpent Secret - C - Snakeblock": AdvData(103030309, "Tidal Reef - South-West"), # Serpent Circlet
            "Tidal Reef A3 Serpent Secret - E - Snakeblock": AdvData(103031308, "Tidal Reef - South-West") # Serpent Circlet
        }
    },
    "Serpent Stacks": {
        "Snakeblocks": {
            "Serpent Stacks A5 - NW - Snakeblock": AdvData(106050804, "Serpent Stacks - Serpent Lock"),
            "Serpent Stacks A5 - NE - Snakeblock": AdvData(106051504, "Serpent Stacks - Serpent Lock"), # Shadow Elementals
            "Serpent Stacks A5 - E - Snakeblock": AdvData(106052007, "Serpent Stacks - Serpent Lock"),
            "Serpent Stacks A8 - SE - Snakeblock": AdvData(106082211, "Serpent Stacks - Mysterious Map"),
            "Serpent Stacks A9 - Snakeblock": AdvData(106091804, "Serpent Stacks - Mysterious Map")
        }
    },
    "Eastern Shoal": {
        "Snakeblocks": {
            "Eastern Shoal A1 - NW - Snakeblock": AdvData(114011003, "Eastern Shoal - South"), # Kite Cloak
            "Eastern Shoal A1 - SW - Snakeblock": AdvData(114011010, "Eastern Shoal - South"), # Kite Cloak
            "Eastern Shoal A1 - N - Snakeblock": AdvData(114011104, "Eastern Shoal - South"), # Kite Cloak
            "Eastern Shoal A1 - S - Snakeblock": AdvData(114011110, "Eastern Shoal - South"), # Kite Cloak
            "Eastern Shoal B0 - Snakeblock": AdvData(114100908, "Eastern Shoal - North-East"),
            "Eastern Shoal B1 - W - Snakeblock": AdvData(114110405, "Eastern Shoal - South"), # Frog Flippers, Earth Elementals
            "Eastern Shoal B1 - NW - Snakeblock": AdvData(114110603, "Eastern Shoal - South"), # Frog Flippers, Earth, Water and Fire Elementals
            "Eastern Shoal B1 - S - Snakeblock": AdvData(114111111, "Eastern Shoal - South"), # Frog Flippers, Earth and Water Elementals
            "Eastern Shoal B1 - NE - Snakeblock": AdvData(114111804, "Eastern Shoal - North-East")
        }
    }



}

# Warps in Logic adds additional routes in logic that could expect you to travel through some of these snake blocks.
# Since warps in logic is a logic rule, it won't add these snakeblocks as checks.
# These snakeblocks are only checks if meteorite randomization is enabled
_meteorite_snakesanity_locations: dict[str, dict[str, dict[str, AdvData]]] = {
    "Ancient Isle": {
        "Snakeblocks": {
            "Ancient Cavern A1 - Snakeblock": AdvData(118011408, "Ancient Cavern - North")
        }
    }
}

_mysterious_meteorite_snakesanity_locations: dict[str, dict[str, dict[str, AdvData]]] = {
    "Forgotten Lagoon": {
        "Snakeblocks": {
            "Forgotten Lagoon A0 - Snakeblock": AdvData(117001409, "Forgotten Lagoon - Meteorite")
        }
    }
}


_exclusion_table = {

}

_events_table = {

}
