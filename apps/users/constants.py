"""Constants specific to the Users app."""

from apps.core.constants import UserRole

# Role display names
ROLE_DISPLAY_NAMES = {
    UserRole.FARMER: 'Farmer',
    UserRole.BUSINESS_OWNER: 'Business Owner',
    UserRole.ADMIN: 'Administrator',
}

# Business categories
BUSINESS_CATEGORIES = [
    ('FERTILIZERS', 'Fertilizers'),
    ('SEEDS', 'Seeds'),
    ('PESTICIDES', 'Pesticides'),
    ('HERBICIDES', 'Herbicides'),
    ('TOOLS', 'Farm Tools & Equipment'),
    ('IRRIGATION', 'Irrigation Systems'),
    ('ANIMAL_FEED', 'Animal Feed'),
    ('VETERINARY', 'Veterinary Supplies'),
    ('GENERAL', 'General Agricultural Supplies'),
    ('GRAIN_TRADER', 'Grain Trader'),
    ('WHOLESALER', 'Agricultural Wholesaler'),
]

# Common crops for farmer profiles
COMMON_CROPS = [
    'Maize', 'Rice', 'Beans', 'Wheat', 'Sorghum',
    'Millet', 'Cassava', 'Potatoes', 'Tomatoes', 'Onions',
    'Cabbage', 'Kale', 'Spinach', 'Bananas', 'Coffee',
    'Tea', 'Sugarcane', 'Cotton', 'Sunflower', 'Soybeans',
    'Groundnuts', 'Sweet Potatoes', 'Yams', 'Carrots',
    'Green Peppers', 'Chili', 'Eggplant', 'Okra', 'Cucumber',
]

# Farm size units
FARM_SIZE_UNITS = [
    ('ACRES', 'Acres'),
    ('HECTARES', 'Hectares'),
    ('SQUARE_METERS', 'Square Meters'),
]