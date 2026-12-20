"""Curated genre rosters for build #102.

Design: the biggest streaming acts in each genre, curated by hand, then
matched against Kworb's Spotify top-3,000-artists-by-streams table
(cutoff ~1.46B lifetime streams on 2026-12-20). Acts below the cutoff
are recorded as missing, not dropped silently: for dance that missing
list is itself a finding (the underground headliners are not in the
streaming elite at all).

Dance acts carry a cohort tag: pioneer (broke before ~2013),
peak-edm (2013-2018 mainstream wave), new-wave (post-2018 streaming/
club wave). Cohorts follow build #57 (2026-11-03) where they overlap.

Genre calls are the author's; borderline acts (Post Malone, The Weeknd,
Becky Hill) are placed once and flagged in the README sensitivity note.
"""

DANCE = [
    # pioneers
    ("Tiësto", "pioneer"), ("David Guetta", "pioneer"),
    ("Calvin Harris", "pioneer"), ("Armin van Buuren", "pioneer"),
    ("deadmau5", "pioneer"), ("Steve Aoki", "pioneer"),
    ("Skrillex", "pioneer"), ("Diplo", "pioneer"),
    ("Afrojack", "pioneer"), ("Hardwell", "pioneer"),
    ("Zedd", "pioneer"), ("Bob Sinclar", "pioneer"),
    ("Dimitri Vegas & Like Mike", "pioneer"), ("Major Lazer", "pioneer"),
    ("Swedish House Mafia", "pioneer"), ("Above & Beyond", "pioneer"),
    ("Paul van Dyk", "pioneer"),
    # peak-EDM wave
    ("Martin Garrix", "peak-edm"), ("Marshmello", "peak-edm"),
    ("The Chainsmokers", "peak-edm"), ("Kygo", "peak-edm"),
    ("Alan Walker", "peak-edm"), ("DJ Snake", "peak-edm"),
    ("Don Diablo", "peak-edm"), ("Oliver Heldens", "peak-edm"),
    ("R3HAB", "peak-edm"), ("Nicky Romero", "peak-edm"),
    ("W&W", "peak-edm"), ("Timmy Trumpet", "peak-edm"),
    ("KSHMR", "peak-edm"), ("Alesso", "peak-edm"),
    ("Galantis", "peak-edm"), ("Jonas Blue", "peak-edm"),
    ("Robin Schulz", "peak-edm"), ("Felix Jaehn", "peak-edm"),
    ("Disclosure", "peak-edm"), ("Flume", "peak-edm"),
    ("ODESZA", "peak-edm"), ("Rudimental", "peak-edm"),
    ("Chase & Status", "peak-edm"), ("Illenium", "peak-edm"),
    ("Gryffin", "peak-edm"), ("Louis The Child", "peak-edm"),
    ("Whethan", "peak-edm"), ("Jax Jones", "peak-edm"),
    ("Sigala", "peak-edm"), ("MK", "peak-edm"),
    # new wave
    ("Fred again..", "new-wave"), ("John Summit", "new-wave"),
    ("FISHER", "new-wave"), ("Dom Dolla", "new-wave"),
    ("Chris Lake", "new-wave"), ("Sonny Fodera", "new-wave"),
    ("James Hype", "new-wave"), ("HUGEL", "new-wave"),
    ("Meduza", "new-wave"), ("Lost Frequencies", "new-wave"),
    ("Topic", "new-wave"), ("Purple Disco Machine", "new-wave"),
    ("Regard", "new-wave"), ("Joel Corry", "new-wave"),
    ("Kungs", "new-wave"), ("Ofenbach", "new-wave"),
    ("Becky Hill", "new-wave"), ("RÜFÜS DU SOL", "new-wave"),
    ("Peggy Gou", "new-wave"), ("Anyma", "new-wave"),
    ("Porter Robinson", "new-wave"), ("Excision", "new-wave"),
    ("Black Coffee", "new-wave"), ("Charlotte de Witte", "new-wave"),
    ("Amelie Lens", "new-wave"), ("Cloonee", "new-wave"),
    ("Mau P", "new-wave"), ("ACRAZE", "new-wave"),
]

POP = [
    "Taylor Swift", "Justin Bieber", "Bruno Mars", "Ed Sheeran",
    "Ariana Grande", "Billie Eilish", "Dua Lipa", "Harry Styles",
    "Olivia Rodrigo", "Sabrina Carpenter", "Miley Cyrus", "Selena Gomez",
    "Shawn Mendes", "Camila Cabello", "Halsey", "Lana Del Rey", "Adele",
    "Beyoncé", "Rihanna", "Lady Gaga", "Katy Perry", "Charlie Puth",
    "Sia", "Zara Larsson", "Tate McRae", "Gracie Abrams", "Chappell Roan",
    "Charli xcx", "Lorde", "Sam Smith", "Lewis Capaldi", "Benson Boone",
    "Teddy Swims", "The Weeknd", "Imagine Dragons", "Maroon 5",
    "OneRepublic", "Coldplay", "Ellie Goulding", "SZA", "Frank Ocean",
    "Post Malone", "Doja Cat", "Demi Lovato", "Nick Jonas",
    "One Direction", "Little Mix", "Jessie J", "Bebe Rexha",
    "Anne-Marie", "Rita Ora", "Jason Derulo", "Pitbull",
]

HIPHOP = [
    "Drake", "Eminem", "Kanye West", "Kendrick Lamar", "Travis Scott",
    "Juice WRLD", "XXXTENTACION", "Lil Uzi Vert", "Future", "Young Thug",
    "21 Savage", "Cardi B", "Nicki Minaj", "Megan Thee Stallion",
    "Tyler, The Creator", "J. Cole", "Lil Baby", "Gunna",
    "Playboi Carti", "Don Toliver", "Metro Boomin", "Jack Harlow",
    "Lil Nas X", "Central Cee", "A$AP Rocky", "Childish Gambino",
    "Logic", "NF", "Flo Rida", "Black Eyed Peas", "Sean Paul",
    "Ice Spice", "Sexyy Red", "GloRilla", "Yeat", "Ken Carson",
    "Destroy Lonely", "Lil Durk", "Kodak Black", "YoungBoy Never Broke Again",
    "Rod Wave", "Polo G", "A Boogie Wit da Hoodie", "NAV", "Bryson Tiller",
    "PARTYNEXTDOOR", "Ty Dolla $ign", "2 Chainz", "Gucci Mane",
    "Lil Wayne", "Snoop Dogg",
]

ROCK = [
    "Metallica", "AC/DC", "Queen", "Guns N' Roses", "Nirvana",
    "Linkin Park", "Arctic Monkeys", "Red Hot Chili Peppers",
    "Foo Fighters", "Green Day", "blink-182", "Twenty One Pilots",
    "Panic! At The Disco", "Fall Out Boy", "My Chemical Romance",
    "Paramore", "The Killers", "Muse", "Radiohead", "Oasis",
    "The Beatles", "Led Zeppelin", "Pink Floyd", "The Rolling Stones",
    "Bon Jovi", "Journey", "Eagles", "Fleetwood Mac", "Elton John",
    "Billy Joel", "U2", "Bastille", "The Lumineers", "Hozier",
    "Noah Kahan", "ABBA", "Bob Marley & The Wailers",
    "Creedence Clearwater Revival", "The Police", "Dire Straits",
    "The 1975", "Glass Animals", "Milky Chance",
    "Kaleo", "X Ambassadors", "AJR", "lovelytheband", "Mother Mother",
    "Cage The Elephant",
]

COUNTRY = [
    "Morgan Wallen", "Luke Combs", "Zach Bryan", "Chris Stapleton",
    "Luke Bryan", "Blake Shelton", "Jason Aldean", "Kenny Chesney",
    "Tim McGraw", "Keith Urban", "Carrie Underwood", "Miranda Lambert",
    "Kacey Musgraves", "Shania Twain", "Dolly Parton", "Johnny Cash",
    "Willie Nelson", "George Strait", "Alan Jackson",
    "Florida Georgia Line", "Dan + Shay", "Kane Brown", "Thomas Rhett",
    "Sam Hunt", "Bailey Zimmerman", "Jelly Roll", "Lainey Wilson",
    "Megan Moroney", "Ella Langley", "Shaboozey", "Tyler Childers",
    "HARDY", "Eric Church", "Dierks Bentley", "Brad Paisley",
    "Rascal Flatts", "Lady A", "Zac Brown Band", "Old Dominion",
    "Parker McCollum", "Cole Swindell", "Dustin Lynch", "Brett Young",
    "Russell Dickerson", "Jordan Davis", "Chase Rice", "Chris Young",
    "Lee Brice", "Kelsea Ballerini", "Maren Morris",
]

LATIN = [
    "Bad Bunny", "Karol G", "Feid", "Shakira", "Peso Pluma", "J Balvin",
    "Maluma", "Daddy Yankee", "Ozuna", "Anuel AA", "Rauw Alejandro",
    "Myke Towers", "Young Miko", "Becky G", "Natti Natasha", "Rosalía",
    "Sebastian Yatra", "Camilo", "Manuel Turizo", "Farruko",
    "Wisin & Yandel", "Don Omar", "Enrique Iglesias", "Marc Anthony",
    "Romeo Santos", "Prince Royce", "Aventura", "Grupo Frontera",
    "Fuerza Regida", "Junior H", "Natanael Cano", "Christian Nodal",
    "Arcángel", "De La Ghetto", "Nicky Jam", "Zion & Lennox",
    "Sech", "Mora", "Eladio Carrion", "Bryant Myers", "Jay Wheeler",
    "Chencho Corleone", "Ryan Castro", "Blessd", "Kris R.",
    "Tito Double P", "Luis R Conriquez", "Xavi", "Gabito Ballesteros",
    "Ivan Cornejo",
]

ROSTERS = {
    "dance": [(n, c) for n, c in DANCE],
    "pop": [(n, "") for n in POP],
    "hip-hop": [(n, "") for n in HIPHOP],
    "rock": [(n, "") for n in ROCK],
    "country": [(n, "") for n in COUNTRY],
    "latin": [(n, "") for n in LATIN],
}
