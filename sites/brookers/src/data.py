# Content for the Brookers concept site. Edit here, then run: python3 src/build.py
SITE = "https://brookers.hitchin.build"
MAIN_PHONE = "01462 434501"
DELIVERY_PHONE = "01462 419894"
INSTAGRAM = "https://www.instagram.com/brookersltd/"
FACEBOOK = "https://www.facebook.com/BrookersLtd/"

# Opening hours: weekday 0=Mon .. 6=Sun -> (open, close) in "HH:MM", or None for closed
BRANCHES = {
    "bilton-road": {
        "name": "Bilton Road",
        "town": "Hitchin",
        "kicker": "DIY & Trade Superstore",
        "lines": ["Unit 7 Bilton Road", "Cadwell Lane", "Hitchin, Herts", "SG4 0SB"],
        "phone": "01462 434501",
        "img": "bilton3",
        "img_ext": "bilton",
        "map_q": "Brookers, Unit 7 Bilton Road, Hitchin SG4 0SB",
        "hours_text": [("Monday – Friday", "7.30am – 5pm"), ("Saturday", "8am – 2pm"), ("Sunday", "Closed")],
        "hours": {0: ("07:30", "17:00"), 1: ("07:30", "17:00"), 2: ("07:30", "17:00"), 3: ("07:30", "17:00"), 4: ("07:30", "17:00"), 5: ("08:00", "14:00"), 6: None},
        "summary": "Our superstore and trade counter, with a yard for heavyside, timber, fencing and landscaping. Building supplies, timber and sheet materials, plumbing and heating, paint mixing, electrical, workwear, tools, ironmongery and fuel.",
        "notes": ["HSS Hire is no longer available at Bilton Road."],
        "depts": ["building-supplies", "timber", "plumbing-heating", "painting-decorating", "electrical-lighting", "landscaping-gardening", "safety-workwear", "household-cleaning", "tools", "fuel-gas", "ironmongery-hardware"],
    },
    "bucklersbury": {
        "name": "Bucklersbury",
        "town": "Hitchin town centre",
        "kicker": "Home, DIY essentials & Post Office",
        "lines": ["39 Bucklersbury", "Hitchin, Herts", "SG5 1BQ"],
        "phone": "01462 419884",
        "img": "bucks",
        "img_ext": "bucks",
        "map_q": "Brookers, 39 Bucklersbury, Hitchin SG5 1BQ",
        "hours_text": [("Monday – Saturday", "9am – 5pm"), ("Sunday", "Closed")],
        "hours": {0: ("09:00", "17:00"), 1: ("09:00", "17:00"), 2: ("09:00", "17:00"), 3: ("09:00", "17:00"), 4: ("09:00", "17:00"), 5: ("09:00", "17:00"), 6: None},
        "summary": "Serving Hitchin town centre for well over 100 years. Kitchenware and small appliances, cleaning and laundry, gardening, pet supplies, electrical and lighting, paint (including Farrow & Ball mixing) and ironmongery. Home of Hitchin's main Post Office.",
        "notes": [],
        "depts": ["kitchenware-appliances", "household-cleaning", "landscaping-gardening", "painting-decorating", "electrical-lighting", "ironmongery-hardware", "plumbing-heating", "fuel-gas", "tools", "safety-workwear"],
    },
}

# Festive overrides (ISO date -> {branch: (open, close) | None})
FESTIVE = {
    "2026-12-13": {"bucklersbury": ("10:00", "16:00")},
    "2026-12-20": {"bucklersbury": ("10:00", "16:00")},
    "2026-12-24": {"bilton-road": None, "bucklersbury": ("09:00", "16:00")},
    "2026-12-25": {"bilton-road": None, "bucklersbury": None},
    "2026-12-26": {"bilton-road": None, "bucklersbury": None},
    "2026-12-27": {"bilton-road": None, "bucklersbury": None},
    "2026-12-28": {"bilton-road": None, "bucklersbury": None},
    "2026-12-29": {"bilton-road": None},
    "2026-12-30": {"bilton-road": None},
    "2026-12-31": {"bilton-road": None, "bucklersbury": ("09:00", "16:00")},
    "2027-01-01": {"bilton-road": None, "bucklersbury": None},
    "2027-01-02": {"bilton-road": None},
    "2027-01-03": {"bilton-road": None},
}
FESTIVE_UNTIL = "2027-01-04"

DEPTS = [
    {
        "slug": "building-supplies", "old": "building-supplies", "name": "Building Materials", "long": "Building Materials & Supplies",
        "img": "building", "icon": "brick", "short": "Heavyside, plaster, insulation, roofing and aggregates at trade prices.",
        "intro": [
            "A full range of building products from industry-leading manufacturers, sold direct to the trade and the public at trade prices — doors, roofing, timber, sheet materials, aggregates, paving, insulation, plaster and plasterboard, fencing and fixings.",
            "Our dedicated Section Heads can advise on large or complex orders, so you get the right products at the best price. It's why so many local trades and serious DIYers make Brookers their first call.",
        ],
        "where": [("bilton-road", "Full range & yard")],
        "services": [("users", "Section Heads for large orders"), ("tag", "Trade prices for everyone"), ("truck", "Local delivery")],
        "brands": ["Supreme Concrete", "GRS Aggregates", "Cemex", "Siniat", "Hunter Plastics", "Knauf Insulation"],
        "ranges": {
            "Heavyside": ["Mortar & concrete", "Ready-mixed concrete", "Aggregates, sand & gravel", "Bricks & brick matching", "Handmade bricks", "Concrete & aerated blocks", "Paving & blocks", "Walling", "Steel & concrete lintels", "Meshes & reinforcing"],
            "Plastering & dry lining": ["Multi-finish & bonding plaster", "Square & taper edge plasterboard", "Sound, fire & vapour check board", "Joint tapes", "Dry lining & plastering tools", "Drywall adhesives & fillers", "Coving & cornice"],
            "Insulation": ["Cavity batts", "Loft insulation", "PU insulation board", "Polystyrene sheet"],
            "Roofing": ["Roofing sheets & felt", "Breathable membrane", "Lead & zinc", "Joists & battens", "PVC soffit & fascia", "Guttering systems"],
        },
        "products": [
            ("Thistle Multi-Finish Plaster 25kg", "British Gypsum finishing plaster with excellent workability and a reliable set."),
            ("Mannok PIR Insulation Board 100mm", "2400 × 1200 high-performance board for walls, roofs and floors."),
            ("GTEC Standard Plasterboard 12.5mm", "2400 × 1200 square edge board to BS EN 520 Type A — ideal for stud partitions."),
            ("Earthwool Loft Roll 100mm", "A1 non-combustible loft insulation, available split for 400 or 600mm joists."),
            ("Hardie Backer Board 12mm", "Cement board that stays strong in wet areas like kitchens and bathrooms."),
            ("Premium Cement 25kg", "Consistent strength with freeze-thaw resistance for brickwork, concrete, render and screed."),
        ],
    },
    {
        "slug": "timber", "old": "timber-supplies", "name": "Timber & Sheet", "long": "Timber & Sheet Materials",
        "img": "timber", "icon": "saw", "short": "Sawn, planed and treated timber, sheet materials, doors and mouldings — with a cutting service.",
        "intro": [
            "We stock sawn, planed and treated timber, plus prepared Meranti and American Oak hardwoods to go with a comprehensive range of mouldings, stair parts and joinery accessories.",
            "Large stocks of plywood, MDF and OSB — including tongue and groove OSB for lofts and floors — and pre-cut pine and melamine boards for shelving and furniture. Internal, external and fire doors are on the shelves, with an even bigger range to order.",
        ],
        "where": [("bilton-road", "Full range")],
        "services": [("saw", "Sheet material cutting service"), ("ruler", "Timber by the metre"), ("door", "Doors to order")],
        "brands": ["Cheshire Mouldings", "LPD Doors"],
        "ranges": {
            "Sheet material": ["MDF", "OSB", "Internal & external ply", "Hardboard", "Loft board", "Perspex", "Cutting service available"],
            "Doors & joinery": ["External doors", "Fire doors", "Internal doors", "Door frames & linings", "Stair parts"],
            "Mouldings": ["Architraves", "Beading", "Dowels", "Ogee & torus skirting", "Primed MDF skirting & architrave", "Picture frame moulding"],
            "Timber": ["Planed softwood by the metre", "Treated softwood cut lengths", "Prepared hardwood by the metre"],
        },
        "products": [
            ("SmartPly FSC OSB3 18mm", "2440 × 1220 knotless, smooth-surfaced board — no sanding needed, even for GRP roofing."),
            ("Meyer Commercial Plywood Class 1 12mm", "Sanded eucalyptus face veneers from sustainable plantations; great for joinery."),
            ("Meyer ATI MDF 18mm", "FSC-certified board with a smooth, clean finish and no natural imperfections."),
            ("CLS 75 C16 50 × 75 2.4m", "Kiln-dried, planed, strength-graded studwork for interior framing."),
        ],
    },
    {
        "slug": "plumbing-heating", "old": "plumbing-heating-supplies", "name": "Plumbing & Heating", "long": "Plumbing & Heating",
        "img": "plumbing", "icon": "pipe", "short": "Pipes, fittings, radiators, controls, drainage and guttering.",
        "intro": [
            "Minor repairs, boiler breakdowns, blockages or a full bathroom or kitchen install — Brookers has the solution.",
            "Radiators, boiler controls and all the fixtures, fittings and ancillaries. Above-ground pipes and fittings, underground drainage, seals, and standard and innovative rainwater and guttering systems.",
        ],
        "where": [("bilton-road", "Full range"), ("bucklersbury", "Limited DIY range")],
        "services": [("wrench", "Trade counter advice"), ("clock", "Open from 7.30am"), ("truck", "Local delivery")],
        "brands": ["Masterflow", "Vado", "Kartell", "Monument Tools", "Hunter Plastics"],
        "ranges": {
            "Central heating": ["Radiators", "Boilers", "Valves", "Pumps", "Controls & thermostats", "Spares & piping"],
            "Fires & heaters": ["Electric fires", "Convection heaters", "Oil-filled heaters", "Gas heaters", "Fire surrounds", "Solid fuel fires & parts"],
            "Pipes & fittings": ["Brass", "Copper", "Plastic", "Chrome", "Galvanised"],
            "Ventilation": ["Ducting", "Extractor fans", "Flues", "Vent bricks"],
            "Plumbing": ["Waste pipes & fittings", "Pan connectors", "Washing machine taps & hoses", "Overflow pipes", "Stopcocks", "Mixing valves", "Pans & sinks"],
        },
        "products": [
            ("Copper Tube 15mm (per metre)", "Strong, durable and Kitemarked to British Standard."),
            ("2GO Close Coupled Rimless WC", "Contemporary, water-efficient rimless pan with soft-close seat."),
            ("Arctic Spray ZE Pipe Freeze", "Freezes pipes in around 2 minutes for repairs without draining down."),
            ("JG Speedfit Straight Connector 15mm", "Push-fit, demountable, for plastic or copper hot, cold and heating pipework."),
        ],
    },
    {
        "slug": "painting-decorating", "old": "painting-decorating", "name": "Painting & Decorating", "long": "Painting & Decorating",
        "img": "paint", "icon": "roller", "short": "Trade and retail paint, colour mixing, woodcare and every decorating tool.",
        "intro": [
            "From priming, painting and sealing to specialist woodcare and masonry coatings — Brookers has the lot. An enormous range of paint with on-site mixing, plus plasters, fillers, wood treatments, varnish, coving and every decorating tool you need.",
            "We're a leading Hertfordshire supplier of Dulux, Crown, Armstead and Macpherson. Our spectrometer-based ‘Magic Eye’ machine at Bilton Road can match and mix almost any colour, and Bucklersbury stocks Farrow & Ball with its own mixing machine — any colour, any finish, while you wait.",
        ],
        "where": [("bilton-road", "Trade paint & Magic Eye mixing"), ("bucklersbury", "Farrow & Ball mixing")],
        "services": [("eye", "‘Magic Eye’ colour matching"), ("droplet", "Farrow & Ball mixed while you wait"), ("users", "Expert decorating advice")],
        "brands": ["Dulux", "Crown", "Farrow & Ball", "Cuprinol", "Ronseal", "Leyland", "Macpherson", "Sadolin", "Armstead"],
        "ranges": {
            "Retail & trade paint": ["Vinyl matt & silk", "Eggshell — oil & quick-dry", "High gloss", "Floor paints", "Masonry paints", "Primers & sealers", "Undercoats"],
            "Woodcare": ["Wood oils", "Wood stains", "Wood preservers & treatments", "Varnish", "Wax polish", "Fillers"],
            "Tools": ["Brushes, rollers & pads", "Trays & pots", "Knives & scrapers", "Strippers", "Sandpapers & abrasives"],
            "Accessories": ["Dust sheets & floor protection", "Masking tape", "Fillers", "Paint additives", "Wet & dry, steel wool"],
            "Wallpapering": ["Lining paper", "Wallpaper adhesive", "Pasting tables", "Wallpaper scissors"],
            "Cleaning": ["Thinners & white spirit", "Brush cleaners", "Paint & varnish remover", "Methylated spirits"],
        },
        "products": [
            ("Dulux Trade Heritage Velvet Matt 5L", "Premium, rich-pigment walls and ceilings finish. Colour mix available."),
            ("Crown Trade Fastflow QD Satin 2.5L", "Water-based satin for joinery and metalwork, quick-dry and low odour. Colour mix available."),
            ("Macpherson Eclipse 10L", "Low-VOC matt, touch dry in 2 hours. White, Magnolia and Light Grey."),
            ("Armstead Contract Matt 10L", "High-opacity contract matt for new plaster. White and Magnolia."),
            ("Dulux Trade Vinyl Matt 5L", "The professionals' favourite — around 17m² per litre. Colour mix available."),
            ("Sadolin Superdec Opaque Satin 5L", "Flexible, durable exterior wood protection. Colour mix available."),
        ],
        "fact": "We supplied 75 gallons of black paint for Queen's stage set when they played Knebworth in 1986.",
    },
    {
        "slug": "kitchenware-appliances", "old": "kitchenware-appliances", "name": "Kitchenware & Appliances", "long": "Kitchenware & Appliances",
        "img": "kitchen", "icon": "pan", "short": "Cookware, tableware, small appliances and gifts in Hitchin town centre.",
        "intro": [
            "From cookware to china, cutlery to pastry cutters and timers — plus small appliances such as irons, kettles, toasters, slow cookers and Henry hoovers.",
            "Hundreds of items make perfect gifts for new homes, birthdays, weddings and retirements, and gift vouchers are available. Most of our kitchenware is at Bucklersbury; Bilton Road stocks more industrially focused appliances.",
        ],
        "where": [("bucklersbury", "Main range"), ("bilton-road", "Industrial appliances")],
        "services": [("gift", "Gift vouchers available"), ("users", "Friendly in-store help"), ("pin", "Hitchin town centre")],
        "brands": ["Joseph Joseph", "Brabantia", "KitchenCraft", "Horwood", "Ulster Weavers", "Rex London"],
        "ranges": {
            "Small appliances": ["Kettles", "Irons", "Blenders & mixers", "Toasters", "Slow cookers"],
            "Cookware": ["Pots & pans", "Baking & ovenware", "Cooking utensils", "Microwave cooking", "Oven gloves", "Foil trays"],
            "Tableware": ["Cutlery", "Crockery", "Glasses", "Serving dishes", "Placemats, coasters & linen", "Salt & pepper grinders"],
            "Food prep": ["Kitchen knives", "Chopping boards", "Mixing bowls", "Weighing & measuring", "Cake decoration"],
            "Storage": ["Bread bins", "Lunch boxes", "Food bags & clips", "Bread & cake tins", "Baskets & crates"],
        },
        "products": [],
    },
    {
        "slug": "electrical-lighting", "old": "electrical-lighting-supplies", "name": "Electrical & Lighting", "long": "Electrical & Lighting",
        "img": "electrical", "icon": "bulb", "short": "Cable, accessories, bulbs, heaters and decorative to site lighting.",
        "intro": [
            "With electrical stock at both Hitchin branches, we cater for householders and professional electricians alike — cable, bulbs, switches, sockets, fuses, plugs, and decorative, industrial and outdoor lighting.",
            "As always, it comes with excellent service from experienced, knowledgeable staff.",
        ],
        "where": [("bilton-road", "Trade & site"), ("bucklersbury", "Household")],
        "services": [("users", "Knowledgeable staff"), ("bulb", "Every bulb fitting"), ("flame", "Portable heating")],
        "brands": ["Fairway Electrical", "Faithfull Power Plus", "Pitacs", "Pik-A-Pac", "Luceco", "Masterplug"],
        "ranges": {
            "Lighting": ["Decorative light fittings", "Lamps", "Security lights", "Site lights"],
            "Light bulbs": ["LED", "Halogen", "Fluorescent strips", "Appliance & specialist bulbs", "Nightlight bulbs"],
            "Batteries & torches": ["Head lamps", "Inspection lights", "Lanterns", "Cycle lamps", "Rechargeable & watch batteries"],
            "Electrical": ["Cable & reels", "Flex & sleeving", "Cable management", "Extension leads & sockets", "Doorbells"],
            "Audio visual": ["Antenna", "Connectors", "Cabling", "Boosters"],
        },
        "products": [
            ("Daewoo 2kW Oil Filled Radiator", "Three heat settings and thermostat, on castors. 3-year warranty."),
            ("Masterplug 5m 4-Socket Worklight Reel", "550-lumen work light with four shuttered sockets."),
            ("Luceco Essence 20W PIR Floodlight", "IP65, 2100 lumens of 4000K light with adjustable sensor."),
            ("Kingavon 2kW Fan Heater", "Two heat settings, cool blow and room thermostat; stands flat or upright."),
        ],
    },
    {
        "slug": "landscaping-gardening", "old": "landscaping-gardening-supplies", "name": "Landscaping & Garden", "long": "Landscaping & Gardening",
        "img": "garden", "icon": "leaf", "short": "Paving, fencing, sleepers and aggregates — plus everyday garden care.",
        "intro": [
            "Our Bilton Road superstore caters for professional landscapers and serious DIY gardeners. Paving, decking, fencing, gates, trellis, sleepers, gravel and decorative aggregates are in the yard and on display in store, alongside tools, planters, compost, lawn care and more.",
            "In Hitchin town centre, Bucklersbury concentrates on the home gardener with a dedicated section for compost, plant care, fertilisers, seeds, bird feeders, watering and hand tools.",
        ],
        "where": [("bilton-road", "Hard landscaping & yard"), ("bucklersbury", "Garden care essentials")],
        "services": [("truck", "Delivery for heavy orders"), ("ruler", "Paving & fencing advice"), ("leaf", "Seasonal garden ranges")],
        "brands": ["Brett Paving", "Digby Stone", "GRS Decorative Aggregates", "Grange Fencing", "Strata Timber", "Cuprinol"],
        "ranges": {
            "Fencing & gates": ["Close board fencing", "Lap fencing", "Concrete, timber & metal posts", "Metal & timber gates", "Gravel boards", "Trellis & screening"],
            "Landscaping": ["Paving & porcelain", "Block paving", "Sleepers", "Softwood decking", "Stone, gravel & chippings", "Artificial grass", "Membranes"],
            "Gardening": ["Compost", "Pots & planters", "Watering & water butts", "Edging", "Garden tools"],
        },
        "products": [
            ("Strata Softwood Sleepers 2400 × 195 × 95mm", "UC4 treated for ground contact; every sleeper unique."),
            ("Strata New Oak Sleepers 2400 × 200 × 100mm", "Sustainably sourced untreated oak for beds, edging and walls."),
            ("Tylap Fence Panel 6ft × 6ft", "Dip-treated with bevelled capping rail and five battens each side."),
            ("Hanson Fast Set Post Fix 20kg", "Sets in under three minutes — one bag per post."),
            ("Brett Broadway Riven Paving 450 × 450", "Great-value natural riven slabs for paths and utility areas."),
        ],
    },
    {
        "slug": "safety-workwear", "old": "safety-workwear-supplies", "name": "Safety & Workwear", "long": "Safety & Workwear",
        "img": "workwear", "icon": "helmet", "short": "Hi-vis, boots, PPE, site safety and janitorial supplies.",
        "intro": [
            "One of the largest, most complete ranges of industrial supplies in Hertfordshire — robust hi-vis, approved protective gear, uniforms, health and safety equipment, keys, and janitorial and catering supplies.",
            "Stay safe and be seen: our range is made to meet the demands of today's high-regulation sites, with dust masks, goggles, hard hats and road and site works essentials. Everything complies with current UK and European safety standards.",
        ],
        "where": [("bilton-road", "Full range"), ("bucklersbury", "Essentials")],
        "services": [("shield", "UK & EU safety standards"), ("helmet", "Site & road works kit"), ("key", "Key cutting")],
        "brands": ["Portwest", "Rodo", "Castle Clothing", "Progressive Safety"],
        "ranges": {
            "Footwear": ["Safety boots", "Safety shoes", "Wellington boots", "Work boots & shoes"],
            "Hi-vis": ["Jackets & coats", "Trousers", "Hoodies & sweatshirts", "Overalls", "Waistcoats & jerkins", "Caps & hats"],
            "Workwear": ["Trousers & shorts", "Polo shirts & t-shirts", "Sweatshirts & hoodies", "Jumpers", "Gloves, hats & socks"],
            "Waterproofs": ["Jackets", "Trousers", "Overalls", "Hats & gloves"],
        },
        "products": [],
    },
    {
        "slug": "household-cleaning", "old": "household-cleaning-supplies", "name": "Household & Cleaning", "long": "Household & Cleaning",
        "img": "household", "icon": "spray", "short": "Cleaning, laundry, waste and janitorial supplies for home and business.",
        "intro": [
            "Bucklersbury is your first choice for household supplies — from light bulbs and plugs to cleaning products and clothes lines. At Bilton Road you'll find janitorial supplies in larger quantities for business and industrial users.",
            "If you can't see what you need on the shelves, just ask — with stock this wide, we can usually help.",
        ],
        "where": [("bucklersbury", "Household range"), ("bilton-road", "Janitorial & bulk")],
        "services": [("users", "Ask us — we'll find it"), ("box", "Bulk janitorial packs"), ("pin", "Town centre convenience")],
        "brands": ["HG", "Brabantia", "Robert Scott", "Deb Swarfega", "Wilsons"],
        "ranges": {
            "Cleaning": ["Cleaners & detergents", "Polishes & waxes", "Carpet cleaning", "Cloths"],
            "Equipment": ["Brushes & brooms", "Dustpans", "Mops & buckets", "Dusters"],
            "Laundry": ["Drying", "Ironing", "Washing", "Dyes"],
            "Waste & recycling": ["Bins & bin liners", "Rubble sacks", "Incinerators"],
        },
        "products": [],
    },
    {
        "slug": "tools", "old": "hand-tools-power-tool-supplies", "name": "Hand & Power Tools", "long": "Hand Tools & Power Tools",
        "img": "tools", "icon": "drill", "short": "Leading tool brands for every trade, with next-day ordering.",
        "intro": [
            "A huge selection of hand and power tools for builders, carpenters, plumbers, decorators and DIYers, from industry-leading manufacturers.",
            "If the tool you need isn't in stock, we can get thousands more for you next day — just ask at the counter.",
        ],
        "where": [("bilton-road", "Full hand & power range"), ("bucklersbury", "DIY hand tools")],
        "services": [("truck", "Next-day ordering on thousands of tools"), ("drill", "Cordless platforms"), ("users", "Trade advice")],
        "brands": ["DeWalt", "Stanley", "Irwin", "Bahco", "Ox Tools", "Einhell", "Black & Decker", "Hikoki", "Monument", "Faithfull"],
        "ranges": {
            "Power tools": ["Drills", "Saws", "Routers", "Grinders", "Heat guns", "Accessories"],
            "Marking & levelling": ["Tape measures", "Rules", "Squares & bevels", "Spirit & laser levels"],
            "Woodworking": ["Chisels", "Clamps", "Planes", "Mitre boxes", "Saw horses & benches"],
            "Plumbing tools": ["Pipe benders & cutters", "Spanners & pliers", "Pressure testing", "Tap reseaters"],
            "Metalworking": ["Files", "Hacksaws", "Snips", "Taps & dies", "Vices", "Screw extractors"],
            "Saws & knives": ["Hand saws", "Knives & blades", "Pen knives"],
        },
        "products": [
            ("DeWalt DCS355N 18V XR Multi-Tool", "Brushless oscillating multi-tool with tool-free blade changes."),
            ("DeWalt DCR009 Bluetooth Speaker", "Rugged, USB-C charging jobsite speaker with up to 16 hours' play."),
        ],
    },
    {
        "slug": "fuel-gas", "old": "solid-fuel-bottled-gas-supplies", "name": "Solid Fuel & Gas", "long": "Solid Fuel & Bottled Gas",
        "img": "fuel", "icon": "flame", "short": "Flogas cylinders, smokeless fuel and kiln-dried logs — collect or delivered.",
        "intro": [
            "Brookers is North Hertfordshire's premier Flogas LPG distributor, supplying trade and retail customers with the full range of butane and propane cylinders — for barbecues, domestic central heating and forklift trucks.",
            "Bilton Road also stocks a large range of bagged solid fuels and logs for open fires, stoves and woodburners. Collect from Bilton Road, or we'll deliver within 25 miles.",
        ],
        "where": [("bilton-road", "Gas & solid fuel"), ("bucklersbury", "Solid fuel only")],
        "services": [("truck", "Delivery within 25 miles"), ("flame", "Butane & propane"), ("leaf", "Ready to Burn fuels")],
        "brands": ["Flogas", "Homefire", "CPL"],
        "ranges": {
            "Solid fuel": ["Smokeless coal", "Kiln-dried logs", "Kindling", "Charcoal", "Firelighters", "Paraffin"],
            "Bottled gas": ["Butane & propane cylinders", "Gas cartridges", "LPG regulators & hose"],
        },
        "products": [
            ("CPN Kiln Dried Logs 60L", "Under 20% moisture — a long natural flame with minimal smoke."),
            ("Homefire Coffee Briquettes 7kg", "Eco-friendly fuel made from recycled coffee grounds."),
            ("Homefire Ovals 25kg", "Burns up to 40% longer than house coal with 80% less smoke."),
            ("Homefire Kindling", "Kiln-dried and packed in a weatherproof bag."),
        ],
    },
    {
        "slug": "ironmongery-hardware", "old": "ironmongery-hardware-supplies", "name": "Ironmongery & Hardware", "long": "Ironmongery & Hardware",
        "img": "ironmongery", "icon": "screw", "short": "Architectural ironmongery, locks, fixings and fastenings.",
        "intro": [
            "A full range of structural and architectural ironmongery and hardware — from stylish door handles to heavy gate hinges, minute machine screws to 6-inch nails.",
            "Our staff know the range inside out and can always find the right product for the job. One very satisfied customer told us we have the best range of architectural ironmongery in the area — we like to think so too.",
        ],
        "where": [("bilton-road", "Full range"), ("bucklersbury", "Home & DIY")],
        "services": [("key", "Security-rated locks"), ("screw", "Loose & boxed fixings"), ("users", "Expert help")],
        "brands": ["Timco", "ForgeFast", "Dale (Assa Abloy)", "Perry", "Soudal", "C-Tec"],
        "ranges": {
            "Door furniture": ["Security-rated locks", "Door handles & knobs", "Door closers", "Panic bolts", "Sliding door fittings"],
            "Outdoor hardware": ["Gate hardware", "Door & gate bolts", "Fence fittings", "Hasps & staples", "Chains"],
            "Ironmongery": ["Hinges", "Brackets", "Pulleys", "Wheels & castors", "Letters & numbers"],
            "Home accessories": ["Hooks of every kind", "Curtain accessories", "Cabinet hardware", "Padlocks & chain"],
            "Screws, nails & fixings": ["Pozi screws", "Drywall screws", "Nails", "Wall & cavity fixings", "Nuts, bolts & washers"],
        },
        "products": [
            ("ForgeFast Elite Woodscrews 4.0 × 50 (900)", "TORX-compatible head and self-drilling thread — no pilot holes."),
            ("Timco C2 Classic Screws 5.0 × 100 (300)", "Twin-cut tip and dual-angle thread for strong pull-out."),
            ("Soudal Fix All High Tack 290ml", "Sealant and adhesive with 320kg/10cm² end strength."),
            ("C-Tec CT1 290ml", "Tribrid sealant/adhesive that bonds wet or dry — even underwater."),
        ],
    },
]

# Projects (home page 'What are you working on?')
PROJECTS = [
    ("Building & extensions", "building-supplies", "brick"),
    ("Decorating", "painting-decorating", "roller"),
    ("Garden & landscaping", "landscaping-gardening", "leaf"),
    ("Plumbing & heating", "plumbing-heating", "pipe"),
    ("Keeping warm", "fuel-gas", "flame"),
    ("Kitchen & home", "kitchenware-appliances", "pan"),
]

TIMELINE = [
    ("1876", "Where it began", "Thomas Brooker buys 49 Station Road, Hitchin (now Walsworth Road) for £178 1s 8d."),
    ("1898", "Bucklersbury opens", "The first branch opens at 39 Bucklersbury — still trading today. A furniture shop across Dacre Road follows."),
    ("1909", "A limited company", "Rapid growth sees T. Brooker & Sons become a limited company, with the family still in the shops every day."),
    ("1914–18", "Pressing on", "While others struggled through the war, Brookers acquired Williams & Son, furnishing ironmongers on Sun Street."),
    ("1930s", "Bigger and brighter", "A major expansion stretches Bucklersbury back onto the site of old cottages; in 1936 the family buys the freehold of its warehouse."),
    ("1959–65", "Hertfordshire's largest", "Further extensions create modern walk-around departments — Brookers is now the biggest business of its kind in the county."),
    ("1976", "Our centenary", "The Brooker family celebrates 100 years of trading in Hitchin."),
    ("1986", "Rock royalty", "We supply 75 gallons of black paint for Queen's stage set at Knebworth."),
    ("Today", "Two Hitchin branches", "The Bilton Road superstore and trade counter, and our Bucklersbury town-centre store and Post Office."),
    ("2026", "150 years", "We mark 150 years of trading — and win Most Engaged Partner at the National Buying Group Awards."),
]

ARCHIVE = [
    ("BROOKERS-1876", "Our first shop on Walsworth Road, Hitchin, 1876."),
    ("image5", "The receipt for our first shop, 6 September 1876 — £178."),
    ("image10", "Thomas Brooker, our founder (centre), in 1933."),
    ("image1", "The Brookers fleet in the 1930s."),
    ("image2", "Our delivery fleet in the 1970s."),
    ("image8", "Inside our Bucklersbury branch."),
    ("image7", "A ‘special invitation’ to see our new showrooms."),
    ("image9", "The Letchworth & Hitchin Brookers marquee at a local show."),
    ("image6", "Outside our Bucklersbury shop — date unknown."),
    ("image4", "An early-1900s advert for petroleum oil from Thomas Brooker, furnishing & general ironmonger."),
    ("image3", "Perambulators! Yes, we used to sell prams."),
    ("image11", "An easy chair for £14 — from an old Brookers flyer."),
]

NEWS_EXTRA = {
    # slug -> (title, category, old slug, image, standfirst)
    "lap-vs-featheredge-fencing": ("Superior Lap vs Featheredge: which fence is right for your garden?", "Garden & landscaping", "grange-fencing", "grange-fencing"),
    "sandtex-trade-masonry": ("Sandtex Trade High Cover Smooth masonry paint", "Paint & woodcare", "sandtex-trade-masonry", "sandtex-trade-masonry"),
    "dulux-weathershield-masonry": ("Dulux Trade Weathershield Smooth Masonry: built to last", "Paint & woodcare", "dulux-trade-smooth-masonry", "dulux-trade-smooth-masonry"),
    "dewalt-bluetooth-speaker": ("Tough sound anywhere: the DeWalt DCR009 speaker", "Tools", "dewalt-usb-c-bluetooth-speaker", "dewalt-usb-c-bluetooth-speaker"),
    "dewalt-multi-tool": ("DeWalt DCS355N: the cordless multi-tool for every job", "Tools", "dewalt-multi-tool", "dewalt-multi-tool"),
    "eclipse-porcelain-paving": ("Brett Eclipse porcelain paving — four colours in our yard", "Garden & landscaping", "eclipse-porcelain-paving", "eclipse-porcelain-paving"),
    "strata-sleepers": ("Oak or softwood? Choosing Strata garden sleepers", "Garden & landscaping", "strata-sleepers", "strata-sleepers"),
    "cuprinol-garden-shades": ("Bring your garden to life with Cuprinol Garden Shades", "Paint & woodcare", "blog-post-title-one-y5mzl", "blog-post-title-one-y5mzl"),
    "dulux-aqua-uniprimer": ("Why Dulux Trade Aqua UniPrimer is a game changer", "Paint & woodcare", "blog-post-title-two-g3yn8", "blog-post-title-two-g3yn8"),
    "barn-paint-guide": ("The ultimate guide to barn paint", "Paint & woodcare", "blog-post-title-three-k8xp2", "blog-post-title-three-k8xp2"),
    "sadolin-superdec": ("Sadolin Superdec: one finish for almost every outdoor surface", "Paint & woodcare", "blog-post-title-four-tgh9e", "blog-post-title-four-tgh9e"),
}
