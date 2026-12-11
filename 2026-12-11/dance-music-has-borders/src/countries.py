"""Apple storefronts sampled, with region + primary-language metadata.

Region/language coding is deliberately coarse (one primary language per
storefront) — it is used only to test whether taste overlap follows
geography/language blocs, not as a linguistic claim.
"""

# code: (name, region, primary_language)
COUNTRIES = {
    # North America
    "us": ("United States", "North America", "English"),
    "ca": ("Canada", "North America", "English"),
    "mx": ("Mexico", "Latin America", "Spanish"),
    # Latin America
    "br": ("Brazil", "Latin America", "Portuguese"),
    "ar": ("Argentina", "Latin America", "Spanish"),
    "cl": ("Chile", "Latin America", "Spanish"),
    "co": ("Colombia", "Latin America", "Spanish"),
    "pe": ("Peru", "Latin America", "Spanish"),
    # Western / Northern Europe
    "gb": ("United Kingdom", "Europe West", "English"),
    "ie": ("Ireland", "Europe West", "English"),
    "de": ("Germany", "Europe West", "German"),
    "at": ("Austria", "Europe West", "German"),
    "ch": ("Switzerland", "Europe West", "German"),
    "fr": ("France", "Europe West", "French"),
    "be": ("Belgium", "Europe West", "Dutch"),
    "nl": ("Netherlands", "Europe West", "Dutch"),
    "es": ("Spain", "Europe West", "Spanish"),
    "pt": ("Portugal", "Europe West", "Portuguese"),
    "it": ("Italy", "Europe West", "Italian"),
    "se": ("Sweden", "Europe North", "Swedish"),
    "no": ("Norway", "Europe North", "Norwegian"),
    "dk": ("Denmark", "Europe North", "Danish"),
    "fi": ("Finland", "Europe North", "Finnish"),
    # Eastern Europe
    "pl": ("Poland", "Europe East", "Polish"),
    "cz": ("Czechia", "Europe East", "Czech"),
    "hu": ("Hungary", "Europe East", "Hungarian"),
    "ro": ("Romania", "Europe East", "Romanian"),
    "gr": ("Greece", "Europe East", "Greek"),
    "tr": ("Turkey", "Europe East", "Turkish"),
    # Middle East / Africa
    "il": ("Israel", "Middle East", "Hebrew"),
    "ae": ("UAE", "Middle East", "Arabic"),
    "sa": ("Saudi Arabia", "Middle East", "Arabic"),
    "eg": ("Egypt", "Middle East", "Arabic"),
    "za": ("South Africa", "Africa", "English"),
    "ng": ("Nigeria", "Africa", "English"),
    "ke": ("Kenya", "Africa", "English"),
    # Asia
    "jp": ("Japan", "Asia East", "Japanese"),
    "kr": ("South Korea", "Asia East", "Korean"),
    "tw": ("Taiwan", "Asia East", "Mandarin"),
    "hk": ("Hong Kong", "Asia East", "Cantonese"),
    "sg": ("Singapore", "Asia SE", "English"),
    "my": ("Malaysia", "Asia SE", "Malay"),
    "id": ("Indonesia", "Asia SE", "Indonesian"),
    "ph": ("Philippines", "Asia SE", "English"),
    "th": ("Thailand", "Asia SE", "Thai"),
    "vn": ("Vietnam", "Asia SE", "Vietnamese"),
    "in": ("India", "Asia South", "Hindi"),
    # Oceania
    "au": ("Australia", "Oceania", "English"),
    "nz": ("New Zealand", "Oceania", "English"),
}

GENRES = {
    "dance": 17,
    "pop": 14,
    "hiphop": 18,
    "country": 6,
    "all": None,
}
