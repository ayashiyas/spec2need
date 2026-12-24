"""Site-wide text and options. Edit this file to rebrand, reword tags, or change links. No logic here."""
BRAND = "SPEC2NEED"
SITE_URL = "spec2need.example.com"      # CHANGE ME: shown in the footer
EMAIL = "team@spec2need.example.com"    # CHANGE ME
TEAM = ["Hisana", "Angel", "Ayash"]
GITHUB = "https://github.com/"           # CHANGE ME

NAV = [("Home", "home"), ("Recommender", "recommender"), ("Smart tools", "tools"), ("Categories", "categories"), ("Contact", "contact")]

# Quick tags in the intake form. Budget tags set a hard limit. Use and style tags add these words to the need text,
# which the matcher and the rule-based extractor then pick up. Edit the words to tune behaviour.
BUDGETS = {"Under AED 100": 100, "Under AED 500": 500, "Under AED 1,500": 1500, "Any budget": None}
USES = {"Work": "office desk work", "Study": "study campus", "Travel": "travel portable", "Home": "home", "Gift": "gift"}
STYLES = {"Durable": "durable strong", "Lightweight": "lightweight portable", "Comfortable": "comfortable",
          "Budget-friendly": "cheap affordable", "Compact": "compact"}

EXAMPLES = ["my phone cable keeps breaking where it bends", "my back hurts when I sit at my desk",
            "my phone battery dies by evening", "my eyes hurt when I study at night"]
HOW = [("01", "Say it", "Type the problem, snap a photo of the object, or speak. No product names needed."),
       ("02", "We match it", "The problem becomes a product type. Real products are checked against your budget and reviews."),
       ("03", "Pick with proof", "Every match shows why it fits, what is not so good, and anything odd in its reviews.")]
