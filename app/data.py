from dataclasses import dataclass
from typing import List


@dataclass
class Plant:
    id: str
    name: str
    description: str
    min_temp: float
    max_temp: float
    humidity: str
    light: str
    care_level: str
    pet_safe: bool


PLANTS_DB: List[Plant] = [
    Plant('snake_plant', 'Snake Plant (سانسيفيريا / جلد النمر)', 'نبات داخلي يتحمل الإضاءة الضعيفة والظل وقلة الري، مناسب للمبتدئين والمكاتب وغرف النوم. Indoor low light drought tolerant easy care.', 15, 35, 'low', 'low', 'easy', False),
    Plant('pothos', 'Pothos (بوتس / اللبلاب)', 'نبات متسلق أو متدلي سريع النمو، يعيش في الإضاءة المتوسطة وغير المباشرة، سهل العناية ويسقى عند جفاف التربة. Trailing indoor plant indirect light beginner friendly.', 15, 32, 'medium', 'indirect', 'easy', False),
    Plant('spider_plant', 'Spider Plant (نبات العنكبوت)', 'نبات داخلي آمن للقطط والكلاب، يتحمل الإضاءة المتوسطة، سهل العناية ومناسب للبيوت التي فيها حيوانات أليفة. Pet safe non-toxic indoor hanging plant.', 13, 30, 'medium', 'indirect', 'easy', True),
    Plant('aloe_vera', 'Aloe Vera (صبار الألوفيرا)', 'صبار عصاري يتحمل الحر والشمس المباشرة والجفاف، مناسب للشباك المشمس ويحتاج ريًا قليلًا. Sunny balcony succulent heat tolerant low water.', 15, 40, 'low', 'direct', 'easy', False),
    Plant('peace_lily', 'Peace Lily (زنبق السلام)', 'نبات داخلي مزهر بأوراق خضراء لامعة، يحب الرطوبة العالية والإضاءة غير المباشرة والري المنتظم. Flowering indoor plant humidity indirect light.', 18, 30, 'high', 'indirect', 'medium', False),
    Plant('areca_palm', 'Areca Palm (نخيل الأريكا)', 'نبات زينة كبير يعطي طابعًا استوائيًا، آمن للحيوانات الأليفة ويحب الإضاءة الساطعة غير المباشرة والرطوبة المتوسطة. Pet friendly indoor palm.', 16, 32, 'medium', 'indirect', 'medium', True),
]
