import os
import sys
import uuid
from datetime import timedelta
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django
django.setup()

from django.contrib.auth.models import User
from django.utils import timezone
from apps.accounts.models import Address, CustomerProfile, Notification
from apps.products.models import Brand, Category, Product, ProductImage
from apps.cart.models import Cart, Coupon, Wishlist, WishlistItem
from apps.orders.models import Order, OrderItem
from apps.payments.models import Payment
from apps.reviews.models import Review


def run():
    print("Seeding NOVAMART database...")

    # 1. Categories (8)
    categories_data = [
        ('Audio', 'audio', 'headphones', 'Studio headphones, wireless earbuds, speakers & creator mics.', '/media/products/audio-headphones.jpg', True),
        ('Workspace', 'workspace', 'laptop', 'Mechanical keyboards, ergonomic stands, desks & precision tools.', '/media/products/workspace-keyboard.jpg', True),
        ('Lighting', 'lighting', 'sun', 'Sculptural desk lamps, cordless lanterns & smart illumination.', '/media/products/lighting-lamp.jpg', True),
        ('Carry', 'carry', 'briefcase', 'Minimalist backpacks, waxed totes, sleeves & leather goods.', '/media/products/carry-backpack.jpg', True),
        ('Wearables', 'wearables', 'watch', 'Smartwatches, precision timepieces & biometric fitness bands.', '/media/products/wear-smartwatch.jpg', True),
        ('Smart Home', 'smart-home', 'home', 'Connected speakers, ambient clocks & modern home essentials.', '/media/products/home-speaker.jpg', True),
        ('Computing', 'computing', 'cpu', 'Ultrabooks, tablets, creator cameras & precision peripherals.', '/media/products/comp-laptop.jpg', True),
        ('Lifestyle', 'lifestyle', 'coffee', 'Specialty drinkware, eyewear, notebooks & everyday rituals.', '/media/products/life-coffee.jpg', True),
    ]
    cats = {}
    for name, slug, icon, desc, img, feat in categories_data:
        c, _ = Category.objects.update_or_create(
            slug=slug,
            defaults={'name': name, 'icon': icon, 'description': desc, 'image_url': img, 'is_featured': feat}
        )
        cats[slug] = c

    # 2. Brands (8)
    brands_data = [
        ('NovaTech', 'novatech', 'Flagship precision acoustics and computing.', 'India'),
        ('Aurelia', 'aurelia', 'Architectural minimalism for modern desks.', 'Germany'),
        ('NordForm', 'nordform', 'Scandinavian lighting and calm living objects.', 'Denmark'),
        ('Kinetix', 'kinetix', 'Performance wearables and motion gear.', 'Japan'),
        ('Lumina', 'lumina', 'Warm adaptive LED illumination.', 'Netherlands'),
        ('Atelier Carry', 'atelier-carry', 'Full-grain leather and waxed canvas goods.', 'Italy'),
        ('ChronoLab', 'chronolab', 'Minimalist horology meets smart sensors.', 'Switzerland'),
        ('Terra Studio', 'terra-studio', 'Sustainable ceramic & daily ritual tools.', 'India'),
    ]
    brands = {}
    for name, slug, desc, country in brands_data:
        b, _ = Brand.objects.update_or_create(
            slug=slug,
            defaults={'name': name, 'description': desc, 'country': country}
        )
        brands[slug] = b

    # 3. Products (32 — 4 per category)
    products_data = [
        # AUDIO (4)
        dict(sku='NM-AUD-001', name='NovaPulse ANC Pro Headphones', cat='audio', brand='novatech', price=18990, disc=15, stock=22, img='audio-headphones.jpg', feat=True, trend=True, new=False, sold=148,
             short='Hybrid 48dB active noise cancellation in anodized aluminum & lambskin.',
             desc='Engineered for uninterrupted focus, NovaPulse ANC Pro pairs custom 42mm beryllium-coated drivers with six-microphone adaptive cancellation and lossless USB-C audio.',
             specs={'Driver': '42mm Beryllium', 'Battery': '48 hrs ANC on', 'Connectivity': 'BT 5.4 / USB-C / 3.5mm', 'Weight': '272 g', 'Warranty': '2 Years'},
             features=['Adaptive 48dB ANC', 'Multipoint pairing', 'Fast charge: 10 min → 6 hrs', 'Memory foam ear cushions'],
             variants=[{'name': 'Obsidian Black', 'hex': '#0F172A'}, {'name': 'Pearl Silver', 'hex': '#CBD5E1'}]),
        dict(sku='NM-AUD-002', name='EchoWeave Portable Speaker', cat='audio', brand='novatech', price=9490, disc=0, stock=31, img='audio-speaker.jpg', feat=True, trend=False, new=True, sold=86,
             short='360° acoustic wool-weave Bluetooth speaker with copper volume dial.',
             desc='Warm room-filling stereo sound packed into an IP67 weather-sealed enclosure with tactile machined copper controls and 20-hour battery life.',
             specs={'Output': '32W RMS Class-D', 'Battery': '20 Hours', 'Rating': 'IP67 Waterproof', 'Dimensions': '164 × 112 × 74 mm'},
             features=['True Wireless Stereo link', 'Weighted copper rotary dial', 'Dual passive bass radiators'],
             variants=[{'name': 'Heather Slate', 'hex': '#64748B'}, {'name': 'Deep Navy', 'hex': '#1E293B'}]),
        dict(sku='NM-AUD-003', name='Pebble Air ANC Earbuds', cat='audio', brand='kinetix', price=11490, disc=18, stock=4, img='audio-earbuds.jpg', feat=False, trend=True, new=False, sold=192,
             short='Ultra-light ceramic-touch earbuds with spatial audio & Qi case.',
             desc='Pocket-sized studio clarity featuring dual-magnet 11mm drivers, transparent ambient mode, and 32 hours of combined wireless playtime.',
             specs={'Driver': '11mm Dual-Magnet', 'ANC Depth': '44 dB', 'Battery': '8 hrs / 32 hrs case', 'Charging': 'USB-C & Qi Wireless'},
             features=['Spatial head-tracking audio', 'IPX5 sweat resistance', 'Dual-mic AI call clarity'],
             variants=[{'name': 'Warm Sand', 'hex': '#D6CFC2'}, {'name': 'Graphite', 'hex': '#334155'}]),
        dict(sku='NM-AUD-004', name='StudioCast USB-C Condenser Mic', cat='audio', brand='aurelia', price=7990, disc=10, stock=14, img='audio-mic.jpg', feat=False, trend=False, new=True, sold=63,
             short='Broadcast-grade cardioid condenser mic for podcasts, calls & vocals.',
             desc='Capture crisp studio narration with zero-latency headphone monitoring, hardware mute touch ring, and an integrated aluminum shock mount.',
             specs={'Polar Pattern': 'Cardioid', 'Sample Rate': '96 kHz / 24-bit', 'Connection': 'USB-C Plug & Play', 'Mount': '5/8" Universal Thread'},
             features=['One-tap capacitive mute', 'Integrated pop filter', 'Direct gain dial'],
             variants=[{'name': 'Matte Obsidian', 'hex': '#111827'}]),

        # WORKSPACE (4)
        dict(sku='NM-WRK-001', name='Aurelia 75 CNC Mechanical Keyboard', cat='workspace', brand='aurelia', price=12990, disc=8, stock=16, img='workspace-keyboard.jpg', feat=True, trend=True, new=False, sold=174,
             short='Gasket-mounted anodized aluminum 75% keyboard with hot-swap switches.',
             desc='Crafted for writers and engineers alike. Precision CNC aluminum body with acoustic silicone dampening, PBT keycaps, and tri-mode wireless connectivity.',
             specs={'Layout': '75% (82 Keys)', 'Chassis': 'CNC 6063 Aluminum', 'Battery': '4000 mAh', 'Connectivity': '2.4GHz / BT 5.2 / USB-C'},
             features=['Hot-swappable switches', 'Double-shot PBT keycaps', 'Mac & Windows dual mode'],
             variants=[{'name': 'Graphite', 'hex': '#1E293B'}, {'name': 'Violet Slate', 'hex': '#6D28D9'}]),
        dict(sku='NM-WRK-002', name='Nord Walnut Laptop Riser', cat='workspace', brand='nordform', price=4990, disc=15, stock=28, img='workspace-stand.jpg', feat=False, trend=False, new=False, sold=112,
             short='Sculpted American walnut & brushed aluminum ergonomic laptop stand.',
             desc='Elevate any 12"–17" laptop to comfortable eye level while keeping desk cables tucked cleanly underneath.',
             specs={'Material': 'Walnut & 5mm Aluminum', 'Angle': '16° Ergonomic Tilt', 'Max Load': '6.5 kg', 'Padding': 'Merino Felt'},
             features=['Passive airflow cooling', 'Non-slip silicone feet', 'Zero-wobble typing frame'],
             variants=[{'name': 'Walnut & Silver', 'hex': '#785032'}, {'name': 'Ebony & Black', 'hex': '#1F2937'}]),
        dict(sku='NM-WRK-003', name='Tera Ceramic Desk Tumbler', cat='workspace', brand='terra-studio', price=1890, disc=0, stock=52, img='workspace-mug.jpg', feat=False, trend=True, new=False, sold=284,
             short='Vacuum-insulated steel tumbler lined with pure true-taste ceramic.',
             desc='Preserves every subtle note of espresso, pour-over, or matcha with zero metallic aftertaste and a leak-proof matte lid.',
             specs={'Capacity': '350 ml', 'Hot / Cold': '6 hrs / 12 hrs', 'Lining': 'BPA-Free Ceramic Coat', 'Diameter': '74 mm'},
             features=['True-taste interior', 'Cup-holder friendly', 'Powder-coated grip'],
             variants=[{'name': 'Sandstone', 'hex': '#CBBBA6'}, {'name': 'Charcoal', 'hex': '#1F2937'}]),
        dict(sku='NM-WRK-004', name='Apex Ultrawide Studio Setup Kit', cat='workspace', brand='aurelia', price=24990, disc=12, stock=3, img='work-desk.jpg', feat=False, trend=False, new=True, sold=39,
             short='Complete modular desk mat, aluminum hub & monitor shelf bundle.',
             desc='Transform cluttered worktables into calm creative cockpits with our solid-core walnut desk riser, wool mat, and Thunderbolt docking strip.',
             specs={'Shelf Width': '108 cm', 'Hub Ports': '7-in-1 USB-C / HDMI', 'Load Rating': '25 kg', 'Finish': 'Matte Anodized'},
             features=['Hidden magnetic cable tray', 'Merino desk pad included', 'Modular add-on slots'],
             variants=[{'name': 'Smoked Oak', 'hex': '#334155'}]),

        # LIGHTING (4)
        dict(sku='NM-LGT-001', name='Solstice Cordless Dome Lamp', cat='lighting', brand='lumina', price=6990, disc=15, stock=19, img='lighting-lamp.jpg', feat=True, trend=True, new=False, sold=156,
             short='Matte black & brushed brass rechargeable mushroom lamp with touch dimmer.',
             desc='Mid-century gallery form meets wireless freedom. Casts a warm 2700K pool of glare-free illumination for up to 36 hours per charge.',
             specs={'Color Temp': '2700K (CRI 95+)', 'Battery': '12–36 hrs', 'Dimming': '3-Step Touch', 'Height': '245 mm'},
             features=['Magnetic USB-C base', 'Glare-free diffuser', 'Weighted brass stem'],
             variants=[{'name': 'Noir & Brass', 'hex': '#111827'}, {'name': 'Warm Ivory', 'hex': '#E7E5E4'}]),
        dict(sku='NM-LGT-002', name='Vela Smoked Glass Lantern', cat='lighting', brand='nordform', price=5490, disc=0, stock=24, img='lighting-lantern.jpg', feat=False, trend=False, new=True, sold=78,
             short='Portable Edison-filament glass lantern on a solid white oak plinth.',
             desc='Move soft evening ambiance from bedside table to balcony dinners with dimmable 2200K warmth and 42-hour endurance.',
             specs={'Brightness': '20–260 Lumens', 'Color Temp': '2200K Warm Glow', 'Battery': '42 hrs low', 'Materials': 'Glass & Oak'},
             features=['Fold-flat carry handle', 'Stepless rotary dimmer', 'Soft flicker-free LED'],
             variants=[{'name': 'Oak & Smoke', 'hex': '#B99A73'}]),
        dict(sku='NM-LGT-003', name='Arc Linear Precision Task Lamp', cat='lighting', brand='lumina', price=7890, disc=12, stock=12, img='lighting-bar.jpg', feat=False, trend=False, new=False, sold=94,
             short='Asymmetric architectural desk bar with solid copper pivot joints.',
             desc='Uniform daylight-balanced desktop lighting with zero screen reflection and smooth 2700K–5000K color tuning.',
             specs={'Color Range': '2700K–5000K', 'CRI': 'Ra 97', 'Power': '14W LED', 'Articulation': '3-Axis Arm'},
             features=['Anti-glare optical lens', 'Memory brightness preset', 'Counterbalanced arm'],
             variants=[{'name': 'Graphite & Copper', 'hex': '#334155'}]),
        dict(sku='NM-LGT-004', name='Halo Suspended Pendant Light', cat='lighting', brand='lumina', price=8490, disc=5, stock=5, img='light-bulb.jpg', feat=False, trend=False, new=True, sold=47,
             short='Minimalist geometric ceiling pendant with dimmable warm-amber globe.',
             desc='Designed for dining islands and quiet studio corners, Halo floats effortlessly on a braided linen cable with warm architectural glow.',
             specs={'Socket': 'E27 Smart LED Incl.', 'Cord Length': '1.8m Adjustable', 'Lumens': '800 lm', 'Finish': 'Brushed Steel'},
             features=['Smart-dimmer compatible', 'Adjustable drop height', 'Hand-blown frosted glass'],
             variants=[{'name': 'Satin Bronze', 'hex': '#78350F'}, {'name': 'Matte White', 'hex': '#F1F5F9'}]),

        # CARRY (4)
        dict(sku='NM-CRY-001', name='Roam 20L Commuter Backpack', cat='carry', brand='atelier-carry', price=8990, disc=14, stock=25, img='carry-backpack.jpg', feat=True, trend=True, new=False, sold=167,
             short='Water-resistant waxed canvas backpack with saddle leather trim.',
             desc='Suspended 16-inch laptop vault, quick-access passport pocket, and breathable contoured back panel built for effortless daily commuting.',
             specs={'Capacity': '20 Liters', 'Laptop Fit': 'Up to 16"', 'Fabric': '18oz Waxed Canvas', 'Weight': '980 g'},
             features=['YKK AquaGuard zippers', 'Luggage pass-through', 'RFID passport slot'],
             variants=[{'name': 'Charcoal & Saddle', 'hex': '#1F2937'}, {'name': 'Olive Canvas', 'hex': '#4D5D4E'}]),
        dict(sku='NM-CRY-002', name='Folio Full-Grain Card Wallet', cat='carry', brand='atelier-carry', price=2990, disc=0, stock=44, img='carry-wallet.jpg', feat=False, trend=False, new=False, sold=231,
             short='Slim vegetable-tanned Italian cognac leather wallet with RFID shield.',
             desc='Cut from full-grain leather and saddle-stitched with waxed linen thread to hold 8 cards and flat bills while developing a rich patina.',
             specs={'Capacity': '6–8 Cards + Notes', 'Thickness': '8 mm', 'Material': 'Italian Leather', 'RFID': 'Shielded Lining'},
             features=['Quick-draw card slot', 'Hand-burnished edges', '3-year craft warranty'],
             variants=[{'name': 'Cognac', 'hex': '#9A5B32'}, {'name': 'Espresso', 'hex': '#3E2B22'}]),
        dict(sku='NM-CRY-003', name='Merino Wool 14" Laptop Sleeve', cat='carry', brand='nordform', price=3490, disc=18, stock=33, img='carry-sleeve.jpg', feat=False, trend=False, new=False, sold=129,
             short='4mm German merino felt sleeve secured by a leather strap & brass snap.',
             desc='Natural bump absorption with refined Nordic poise. Rear pocket holds a notebook, charger, or tablet.',
             specs={'Fits': '13"–14.2" Laptops', 'Material': '4mm Merino Felt', 'Weight': '240 g', 'Closure': 'Brass Snap Strap'},
             features=['Moisture-repellent felt', 'Rear document slip', 'Scratch-free lining'],
             variants=[{'name': 'Oatmeal Grey', 'hex': '#B9B3A9'}, {'name': 'Slate Felt', 'hex': '#475569'}]),
        dict(sku='NM-CRY-004', name='Nomad Executive Leather Tote', cat='carry', brand='atelier-carry', price=11990, disc=10, stock=8, img='carry-tote.jpg', feat=False, trend=True, new=True, sold=58,
             short='Structured full-grain carryall designed for workdays and weekend flights.',
             desc='Balanced rolled leather handles, magnetic top closure, padded laptop divider, and dedicated tumbler sleeve keep everything poised.',
             specs={'Capacity': '18 Liters', 'Laptop Fit': 'Up to 15.6"', 'Material': 'Full-Grain Leather', 'Weight': '1.05 kg'},
             features=['Internal bottle pocket', 'Protective brass feet', 'Detachable shoulder strap'],
             variants=[{'name': 'Tan Saddle', 'hex': '#92400E'}, {'name': 'Noir', 'hex': '#0F172A'}]),

        # WEARABLES (4)
        dict(sku='NM-WBL-001', name='ChronoX Minimal Smartwatch', cat='wearables', brand='chronolab', price=15990, disc=12, stock=17, img='wear-smartwatch.jpg', feat=True, trend=True, new=True, sold=205,
             short='Sapphire-glass OLED smartwatch with 10-day battery & ECG sensors.',
             desc='Swiss-inspired minimalist dial housing advanced heart-rate variability, sleep staging, SpO2 tracking, and contactless NFC readiness.',
             specs={'Display': '1.43" Sapphire AMOLED', 'Battery': '10 Days Typical', 'Waterproof': '5 ATM Swim Ready', 'Case': 'Titanium Alloy'},
             features=['Always-on minimalist faces', 'Dual-band GPS', '24/7 biometric wellness'],
             variants=[{'name': 'Titanium Silver', 'hex': '#CBD5E1'}, {'name': 'Midnight Navy', 'hex': '#0F172A'}]),
        dict(sku='NM-WBL-002', name='Meridian Automatic Dress Watch', cat='wearables', brand='chronolab', price=21990, disc=0, stock=6, img='wear-watch-classic.jpg', feat=False, trend=False, new=False, sold=74,
             short='Japanese automatic movement framed in 40mm surgical steel & calfskin.',
             desc='Timeless mechanical craftsmanship with exhibition sapphire caseback, 42-hour power reserve, and quick-release stitched straps.',
             specs={'Movement': '24-Jewel Automatic', 'Case Size': '40 mm', 'Crystal': 'Domed Sapphire', 'Reserve': '42 Hours'},
             features=['Zero battery required', 'Exhibition glass back', '50m water resistance'],
             variants=[{'name': 'Champagne / Brown', 'hex': '#92400E'}, {'name': 'Onyx / Black', 'hex': '#111827'}]),
        dict(sku='NM-WBL-003', name='Kinetix Pulse Fitness Band', cat='wearables', brand='kinetix', price=4990, disc=20, stock=38, img='wear-fitness.jpg', feat=False, trend=True, new=False, sold=319,
             short='Featherlight 21g wellness tracker with 14-day endurance & VO2 insights.',
             desc='Built for runners, swimmers, and deep sleepers. Captures resting heart rate, readiness scores, and automatic workout recognition.',
             specs={'Weight': '21 g', 'Battery': '14 Days', 'Rating': '5 ATM Waterproof', 'Sensors': 'HR / SpO2 / Skin Temp'},
             features=['Silent vibrating alarm', 'Auto workout detection', 'Breathable knit strap'],
             variants=[{'name': 'Obsidian', 'hex': '#0F172A'}, {'name': 'Violet Dusk', 'hex': '#6D28D9'}]),
        dict(sku='NM-WBL-004', name='Apex Titanium Sport Watch', cat='wearables', brand='kinetix', price=27990, disc=10, stock=4, img='wear-chrono.jpg', feat=False, trend=False, new=True, sold=51,
             short='Rugged multi-sport GPS watch with solar glass & topographic maps.',
             desc='Built for marathons, trail summits, and open-water endurance with titanium bezel protection and 28-day expedition battery mode.',
             specs={'Battery': '28 Days Solar Mode', 'Navigation': 'Multi-GNSS Maps', 'Waterproof': '10 ATM', 'Bezel': 'Grade-5 Titanium'},
             features=['Offline trail maps', 'Training readiness coach', 'Barometric altimeter'],
             variants=[{'name': 'Stealth Black', 'hex': '#1E293B'}]),

        # SMART HOME (4)
        dict(sku='NM-SMH-001', name='SonosCraft Home Acoustics Hub', cat='smart-home', brand='novatech', price=16490, disc=10, stock=15, img='home-speaker.jpg', feat=False, trend=True, new=False, sold=98,
             short='Hi-Fi multi-room smart speaker with spatial room-calibration mic.',
             desc='Automatically tunes bass and treble to your room geometry using integrated acoustic microphones and dual silk-dome tweeters.',
             specs={'Drivers': '4-Driver Hi-Fi Array', 'Connectivity': 'Wi-Fi 6 / AirPlay / BT', 'Voice': 'Privacy Mic Switch', 'Finish': 'Brushed Aluminum'},
             features=['True room calibration', 'Multi-room sync', 'Lossless streaming'],
             variants=[{'name': 'Matte Obsidian', 'hex': '#0F172A'}, {'name': 'Chalk White', 'hex': '#E2E8F0'}]),
        dict(sku='NM-SMH-002', name='Lumen Arc Floor Uplight', cat='smart-home', brand='lumina', price=12490, disc=15, stock=11, img='home-lamp-modern.jpg', feat=False, trend=False, new=True, sold=62,
             short='App-ready ambient floor lamp syncing warm light to sunset circadian cues.',
             desc='Washes entire walls in calming indirect gradients that shift gently from crisp morning daylight to restorative ember glow at dusk.',
             specs={'Output': '1400 Lumens', 'Modes': 'Circadian / Focus / Night', 'Height': '142 cm', 'Control': 'Touch & App Ready'},
             features=['Automatic sunrise fade', 'Weighted steel base', 'Ultra-low standby draw'],
             variants=[{'name': 'Matte Slate', 'hex': '#334155'}]),
        dict(sku='NM-SMH-003', name='Tempo Analog Smart Alarm Clock', cat='smart-home', brand='nordform', price=4290, disc=0, stock=27, img='home-clock.jpg', feat=False, trend=False, new=False, sold=141,
             short='Whisper-quiet bedside timepiece with gentle progressive chime & backlight.',
             desc='Reclaim calm mornings without phone notifications. Tempo pairs silent sweeping hands with a subtle warm nightlight touch bar.',
             specs={'Movement': 'Silent Sweep Quartz', 'Size': '110 × 110 × 52 mm', 'Alarm': 'Progressive 4-Stage', 'Battery': '12 Months AA'},
             features=['Zero ticking noise', 'Soft touch snooze', 'Warm amber night glow'],
             variants=[{'name': 'Brushed Brass', 'hex': '#B45309'}, {'name': 'Midnight', 'hex': '#0F172A'}]),
        dict(sku='NM-SMH-004', name='Botanica Self-Watering Planter', cat='smart-home', brand='terra-studio', price=2490, disc=8, stock=35, img='home-plant.jpg', feat=False, trend=True, new=False, sold=188,
             short='Matte stoneware ceramic planter with hidden 14-day capillary reservoir.',
             desc='Keeps indoor foliage thriving while you travel thanks to an invisible cotton-wick hydration chamber inside sculpted matte ceramic.',
             specs={'Diameter': '16 cm', 'Reservoir': 'Up to 14 Days', 'Material': 'Kiln-Fired Stoneware', 'Tray': 'Integrated Watertight'},
             features=['Zero messy saucers', 'Optimal root aeration', 'Hand-glazed finish'],
             variants=[{'name': 'Cloud White', 'hex': '#F8FAFC'}, {'name': 'Terracotta', 'hex': '#C2410C'}]),

        # COMPUTING (4)
        dict(sku='NM-CMP-001', name='NovaBook Air 14 Ultrabook', cat='computing', brand='novatech', price=84990, disc=8, stock=9, img='comp-laptop.jpg', feat=True, trend=True, new=True, sold=82,
             short='14" Liquid Retina creator laptop with 18-hour battery in 1.2kg alloy.',
             desc='Whisper-quiet fanless performance paired with color-accurate P3 display, backlit precision keyboard, and dual Thunderbolt 4 ports.',
             specs={'Processor': '10-Core ARM NPU SoC', 'Memory / SSD': '16GB / 512GB NVMe', 'Display': '14.2" 2.8K P3 120Hz', 'Battery': '18 Hours'},
             features=['Studio-grade speakers', 'Fingerprint power key', '100% recycled aluminum'],
             variants=[{'name': 'Space Silver', 'hex': '#94A3B8'}, {'name': 'Midnight Navy', 'hex': '#0F172A'}]),
        dict(sku='NM-CMP-002', name='SlatePad Pro 11" Creator Tablet', cat='computing', brand='novatech', price=42990, disc=10, stock=13, img='comp-tablet.jpg', feat=False, trend=False, new=True, sold=67,
             short='Ultra-thin 5.4mm OLED canvas built for sketching, reading & productivity.',
             desc='Supports pressure-sensitive magnetic stylus input, desktop windowing, and all-day 12-hour battery in a featherlight 460g frame.',
             specs={'Display': '11" Tandem OLED 120Hz', 'Storage': '256GB', 'Thickness': '5.4 mm', 'Weight': '460 g'},
             features=['Magnetic stylus dock', 'Quad stereo speakers', 'Desktop keyboard ready'],
             variants=[{'name': 'Silver Slate', 'hex': '#CBD5E1'}]),
        dict(sku='NM-CMP-003', name='PrecisionFlow Wireless Mouse', cat='computing', brand='aurelia', price=4490, disc=15, stock=41, img='comp-mouse.jpg', feat=False, trend=True, new=False, sold=248,
             short='Sculpted silent-click wireless mouse with electromagnetic MagScroll.',
             desc='Glide through thousands of lines in silence. Pair across three devices simultaneously and recharge via USB-C in minutes.',
             specs={'DPI': '400 – 8000 Optical', 'Battery': '70 Days per charge', 'Buttons': '6 Programmable', 'Weight': '96 g'},
             features=['Near-silent clicks', 'Tracks on glass', 'Instant 3-device switch'],
             variants=[{'name': 'Pearl White', 'hex': '#F1F5F9'}, {'name': 'Graphite', 'hex': '#1E293B'}]),
        dict(sku='NM-CMP-004', name='Lensex Instant Mirrorless Camera', cat='computing', brand='kinetix', price=54990, disc=5, stock=2, img='comp-camera.jpg', feat=False, trend=False, new=True, sold=29,
             short='Retro-modern APS-C compact camera with film simulation dials & 4K60.',
             desc='Tactile aluminum aperture and shutter dials invite mindful photography, delivering crisp low-light detail straight out of camera.',
             specs={'Sensor': '26MP APS-C BSI', 'Video': '4K 60fps 10-bit', 'Lens Mount': '35mm f/1.8 Included', 'Weight': '395 g'},
             features=['Built-in film recipes', 'Flip touch LCD', 'USB-C webcam mode'],
             variants=[{'name': 'Classic Silver/Black', 'hex': '#334155'}]),

        # LIFESTYLE (4)
        dict(sku='NM-LIF-001', name='Barista Pour-Over Glass Carafe Set', cat='lifestyle', brand='terra-studio', price=3790, disc=10, stock=23, img='life-coffee.jpg', feat=False, trend=True, new=False, sold=144,
             short='Hand-blown borosilicate carafe & fluted dripper for silky morning brews.',
             desc='Designed for balanced extraction and slow rituals. Includes double-wall tasting glass and walnut thermal collar.',
             specs={'Capacity': '600 ml', 'Material': 'Borosilicate Glass', 'Collar': 'American Walnut', 'Filters': '40 Unbleached Incl.'},
             features=['Heat-safe handle collar', 'Dishwasher safe glass', 'Even flow rib geometry'],
             variants=[{'name': 'Clear & Walnut', 'hex': '#785032'}]),
        dict(sku='NM-LIF-002', name='PureVessel 750ml Insulated Flask', cat='lifestyle', brand='terra-studio', price=1990, disc=0, stock=58, img='life-bottle.jpg', feat=False, trend=False, new=False, sold=276,
             short='Triple-insulated stainless bottle keeping water icy cold for 24 hours.',
             desc='Slim ergonomic grip, wide ice-friendly mouth, and sweat-free matte powder finish crafted for gym bags and road trips.',
             specs={'Capacity': '750 ml', 'Cold Retention': '24 Hours', 'Hot Retention': '12 Hours', 'Steel': '18/8 Food Grade'},
             features=['Leak-proof twist cap', 'BPA & toxin free', 'Zero condensation exterior'],
             variants=[{'name': 'Stone Matte', 'hex': '#CBD5E1'}, {'name': 'Deep Navy', 'hex': '#1E293B'}]),
        dict(sku='NM-LIF-003', name='Solis Acetate Polarized Sunglasses', cat='lifestyle', brand='atelier-carry', price=6490, disc=20, stock=14, img='life-sunglasses.jpg', feat=False, trend=True, new=True, sold=118,
             short='Plant-based Italian acetate frames with UV400 polarized Carl-grade lenses.',
             desc='Hand-finished five-barrel stainless hinges and anti-reflective polarized optics reduce harsh glare while staying featherlight.',
             specs={'Protection': 'UV400 Polarized', 'Frame': 'Bio-Acetate', 'Lens Width': '51 mm', 'Case': 'Leather Fold Case Incl.'},
             features=['Scratch-hardened coating', 'Balanced nose bridge', '5-barrel steel hinges'],
             variants=[{'name': 'Classic Obsidian', 'hex': '#0F172A'}, {'name': 'Tortoise Amber', 'hex': '#78350F'}]),
        dict(sku='NM-LIF-004', name='Chronicle Lay-Flat Hardcover Journal', cat='lifestyle', brand='nordform', price=1290, disc=0, stock=65, img='life-notebook.jpg', feat=False, trend=False, new=False, sold=312,
             short='120gsm fountain-pen-friendly ivory paper bound in woven linen cloth.',
             desc='Opens perfectly flat at 180° with two silk ribbon markers, numbered dot-grid pages, and expandable rear archive pocket.',
             specs={'Pages': '240 Numbered (Dot Grid)', 'Paper': '120 gsm Acid-Free', 'Size': 'A5 (148 × 210 mm)', 'Cover': 'Woven Linen'},
             features=['Zero ink bleed-through', '180° Smyth-sewn binding', 'Back gusseted pocket'],
             variants=[{'name': 'Warm Linen', 'hex': '#D6CFC2'}, {'name': 'Slate Violet', 'hex': '#4C1D95'}]),
    ]

    created_products = []
    for p in products_data:
        img_path = f"/media/products/{p['img']}"
        obj, _ = Product.objects.update_or_create(
            sku=p['sku'],
            defaults={
                'name': p['name'],
                'category': cats[p['cat']],
                'brand': brands[p['brand']],
                'short_description': p['short'],
                'description': p['desc'],
                'price': Decimal(str(p['price'])),
                'discount_percent': p['disc'],
                'stock': p['stock'],
                'low_stock_threshold': 6,
                'specifications': p['specs'],
                'features': p['features'],
                'variants': p['variants'],
                'primary_image_url': img_path,
                'sold_count': p['sold'],
                'is_featured': p['feat'],
                'is_trending': p['trend'],
                'is_new_arrival': p['new'],
                'is_active': True,
            }
        )
        if not obj.gallery_images.exists():
            ProductImage.objects.create(product=obj, image_url=img_path, alt_text=p['name'], sort_order=0)
        created_products.append(obj)

    # 4. Coupons (3 active)
    now = timezone.now()
    coupons_data = [
        ('NOVA10', '10% off your entire order', 'percent', Decimal('10'), Decimal('0'), Decimal('3000')),
        ('SAVE500', 'Flat ₹500 off orders above ₹2,500', 'fixed', Decimal('500'), Decimal('2500'), None),
        ('TECH15', '15% off orders above ₹10,000', 'percent', Decimal('15'), Decimal('10000'), Decimal('5000')),
    ]
    for code, desc, dtype, val, min_p, max_d in coupons_data:
        Coupon.objects.update_or_create(
            code=code,
            defaults={
                'description': desc,
                'discount_type': dtype,
                'discount_value': val,
                'min_purchase': min_p,
                'max_discount': max_d,
                'valid_from': now - timedelta(days=2),
                'valid_until': now + timedelta(days=180),
                'is_active': True,
            }
        )

    # 5. Users (Admin + 2 Customers)
    admin_user, created_admin = User.objects.get_or_create(
        username='admin',
        defaults={'email': 'admin@novamart.store', 'first_name': 'Vikram', 'last_name': 'Menon', 'is_staff': True, 'is_superuser': True}
    )
    if created_admin:
        admin_user.set_password('NovaAdmin123')
        admin_user.save()
    CustomerProfile.objects.get_or_create(user=admin_user, defaults={'phone': '+91 98400 00001'})

    cust1, created_c1 = User.objects.get_or_create(
        username='arjun',
        defaults={'email': 'customer@novamart.store', 'first_name': 'Arjun', 'last_name': 'Nair'}
    )
    if created_c1:
        cust1.set_password('NovaCustomer123')
        cust1.save()
    CustomerProfile.objects.get_or_create(
        user=cust1, defaults={'phone': '+91 98400 12345', 'preferred_categories': ['audio', 'workspace', 'wearables']}
    )
    Cart.objects.get_or_create(user=cust1)
    wl1, _ = Wishlist.objects.get_or_create(user=cust1)

    cust2, created_c2 = User.objects.get_or_create(
        username='priya',
        defaults={'email': 'priya@novamart.store', 'first_name': 'Priya', 'last_name': 'Sundaram'}
    )
    if created_c2:
        cust2.set_password('NovaCustomer123')
        cust2.save()
    CustomerProfile.objects.get_or_create(
        user=cust2, defaults={'phone': '+91 98410 54321', 'preferred_categories': ['lighting', 'lifestyle', 'carry']}
    )

    # Address for demo customer
    if not Address.objects.filter(user=cust1).exists():
        Address.objects.create(
            user=cust1, label='home', full_name='Arjun Nair', phone='+91 98400 12345',
            street_address='42 Indiranagar 100 Feet Road', apartment='Apt 4B',
            city='Bengaluru', state='Karnataka', postal_code='560038', is_default=True
        )
        Address.objects.create(
            user=cust1, label='work', full_name='Arjun Nair', phone='+91 98400 12345',
            street_address='14 Anna Salai, Teynampet Tech Park', apartment='Floor 7',
            city='Chennai', state='Tamil Nadu', postal_code='600018', is_default=False
        )

    # Wishlist starter items
    if not wl1.items.exists():
        for sku in ['NM-CMP-001', 'NM-WBL-002', 'NM-LGT-001']:
            prod = Product.objects.filter(sku=sku).first()
            if prod:
                WishlistItem.objects.get_or_create(wishlist=wl1, product=prod)

    # 6. Historical Orders (spanning last 25 days for rich Chart.js analytics!)
    if not Order.objects.exists():
        order_scenarios = [
            (cust1, 'delivered', 'sandbox_card', ['NM-AUD-001', 'NM-WRK-003'], 22, 'Bengaluru', 'Karnataka'),
            (cust2, 'delivered', 'cod', ['NM-LGT-001', 'NM-LIF-001'], 18, 'Chennai', 'Tamil Nadu'),
            (cust1, 'delivered', 'sandbox_upi', ['NM-WBL-001'], 14, 'Bengaluru', 'Karnataka'),
            (cust2, 'shipped', 'sandbox_card', ['NM-CRY-001', 'NM-CRY-002'], 9, 'Mumbai', 'Maharashtra'),
            (cust1, 'processing', 'cod', ['NM-WRK-001', 'NM-CMP-003'], 5, 'Chennai', 'Tamil Nadu'),
            (cust2, 'confirmed', 'sandbox_upi', ['NM-SMH-001'], 2, 'Hyderabad', 'Telangana'),
            (cust1, 'confirmed', 'sandbox_card', ['NM-AUD-002', 'NM-LIF-004'], 0, 'Bengaluru', 'Karnataka'),
        ]
        for idx, (user, st, pmethod, skus, days_ago, city, state) in enumerate(order_scenarios, start=1):
            prods = [Product.objects.get(sku=s) for s in skus]
            sub = sum(p.effective_price for p in prods)
            deliv = Decimal('0.00') if sub >= Decimal('2999') else Decimal('149.00')
            tot = sub + deliv
            created_dt = timezone.now() - timedelta(days=days_ago)
            o = Order.objects.create(
                order_number=f"NM-2026-10{idx:02d}",
                user=user,
                status=st,
                payment_method=pmethod,
                subtotal=sub,
                discount_amount=Decimal('0.00'),
                delivery_charge=deliv,
                total_amount=tot,
                shipping_name=f"{user.first_name} {user.last_name}",
                shipping_phone='+91 98400 12345',
                shipping_street='42 Main Avenue, Studio District',
                shipping_city=city,
                shipping_state=state,
                shipping_postal_code='600001',
                tracking_number=f"TRK{uuid.uuid4().hex[:8].upper()}",
            )
            Order.objects.filter(pk=o.pk).update(created_at=created_dt)
            for p in prods:
                OrderItem.objects.create(
                    order=o, product=p, product_name=p.name, product_sku=p.sku,
                    product_image=p.image_display_url, variant='Standard',
                    unit_price=p.effective_price, quantity=1, line_total=p.effective_price
                )
            Payment.objects.create(
                order=o, method=pmethod, amount=tot,
                status='paid' if st == 'delivered' else ('sandbox_authorized' if pmethod != 'cod' else 'pending'),
                transaction_ref=f"{'SBX' if pmethod != 'cod' else 'COD'}-{uuid.uuid4().hex[:10].upper()}",
                is_sandbox=(pmethod != 'cod'),
            )

    # 7. Verified Reviews
    sample_review_texts = [
        (5, 'Exceeded every expectation', 'Refined materials, crisp performance, and thoughtfully packaged. Easily one of my best purchases this year.'),
        (5, 'Worth every rupee', 'Comparing directly against international flagship brands — NOVAMART nails both aesthetics and reliability.'),
        (4, 'Minimalist perfection', 'Clean design language and super dependable day to day. Fast delivery and great support.'),
    ]
    for p in created_products:
        if not p.reviews.exists():
            r_user = cust1 if p.id % 2 == 0 else cust2
            rating, title, comment = sample_review_texts[p.id % len(sample_review_texts)]
            verified = OrderItem.objects.filter(order__user=r_user, product=p).exists()
            Review.objects.create(
                product=p, user=r_user, rating=rating, title=title, comment=comment,
                is_verified_purchase=verified
            )
            p.rating = Decimal(str(rating))
            p.review_count = 1
            p.save(update_fields=['rating', 'review_count'])

    # Starter notification for demo customer
    if not Notification.objects.filter(user=cust1).exists():
        Notification.objects.create(
            user=cust1,
            title='Welcome to NOVAMART',
            message='Use code NOVA10 for 10% off or TECH15 for 15% off orders over ₹10,000.',
            notif_type='promo',
            link='/products.html?on_sale=1'
        )
        Notification.objects.create(
            user=cust1,
            title='Order NM-2026-1005 Processing',
            message='Your Aurelia 75 Mechanical Keyboard bundle is being carefully packed.',
            notif_type='order',
            link='/orders.html'
        )

    print(f"Done! Seeded {Category.objects.count()} categories, {Brand.objects.count()} brands, {Product.objects.count()} products, {Order.objects.count()} orders, {Coupon.objects.count()} coupons.")
    print("Demo Customer -> customer@novamart.store / NovaCustomer123")
    print("Demo Admin    -> admin@novamart.store / NovaAdmin123")


if __name__ == '__main__':
    run()
