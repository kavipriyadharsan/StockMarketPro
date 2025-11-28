from flask import Flask, render_template, redirect, url_for, flash, request
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import random
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'stockmarket-secret-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///stockmarket.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    wallet_balance = db.Column(db.Float, default=100000.00)

class Stock(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    symbol = db.Column(db.String(10), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)

class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    stock_id = db.Column(db.Integer, db.ForeignKey('stock.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Float, nullable=False)
    type = db.Column(db.String(10), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

class Portfolio(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    stock_id = db.Column(db.Integer, db.ForeignKey('stock.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

with app.app_context():
    db.create_all()
    # Clear existing stocks and add all 1000 stocks
    Stock.query.delete()
    db.session.commit()
    stocks = [
            ('AAPL', 'Apple Inc.', 175.50), ('MSFT', 'Microsoft Corp.', 334.75), ('GOOGL', 'Alphabet Inc.', 2750.25),
            ('AMZN', 'Amazon.com Inc.', 3380.50), ('TSLA', 'Tesla Inc.', 1023.45), ('NVDA', 'NVIDIA Corp.', 789.01),
            ('META', 'Meta Platforms', 345.67), ('NFLX', 'Netflix', 456.78), ('JPM', 'JPMorgan Chase', 145.67),
            ('V', 'Visa', 234.56), ('JNJ', 'Johnson & Johnson', 167.89), ('WMT', 'Walmart', 145.67),
            ('PG', 'Procter & Gamble', 156.78), ('HD', 'Home Depot', 345.67), ('DIS', 'Walt Disney', 123.45),
            ('BAC', 'Bank of America', 34.56), ('KO', 'Coca-Cola', 56.78), ('PFE', 'Pfizer', 45.67),
            ('INTC', 'Intel', 45.67), ('CSCO', 'Cisco Systems', 54.32), ('VZ', 'Verizon', 38.90),
            ('ADBE', 'Adobe', 520.45), ('CRM', 'Salesforce', 234.56), ('ORCL', 'Oracle', 89.01),
            ('IBM', 'IBM', 145.67), ('QCOM', 'QUALCOMM', 156.78), ('TXN', 'Texas Instruments', 178.90),
            ('UNH', 'UnitedHealth Group', 456.78), ('LLY', 'Eli Lilly', 345.67), ('XOM', 'Exxon Mobil', 89.01),
            ('CVX', 'Chevron', 123.45), ('ABBV', 'AbbVie', 145.67), ('PEP', 'PepsiCo', 167.89),
            ('TMO', 'Thermo Fisher Scientific', 567.89), ('ABT', 'Abbott Laboratories', 123.45), ('COST', 'Costco', 534.21),
            ('MRK', 'Merck', 89.01), ('AVGO', 'Broadcom', 567.89), ('ACN', 'Accenture', 234.56),
            ('LIN', 'Linde', 345.67), ('NKE', 'Nike', 123.45), ('DHR', 'Danaher', 234.56),
            ('TM', 'Toyota Motor', 156.78), ('NEE', 'NextEra Energy', 78.90), ('PM', 'Philip Morris', 89.01),
            ('RTX', 'Raytheon Technologies', 89.01), ('UPS', 'United Parcel Service', 178.90), ('LOW', 'Lowe\'s', 234.56),
            ('HON', 'Honeywell', 198.76), ('SPGI', 'S&P Global', 345.67), ('GS', 'Goldman Sachs', 345.67),
            ('MS', 'Morgan Stanley', 89.01), ('CAT', 'Caterpillar', 234.56), ('INTU', 'Intuit', 456.78),
            ('ISRG', 'Intuitive Surgical', 345.67), ('BKNG', 'Booking Holdings', 2456.78), ('AXP', 'American Express', 156.78),
            ('DE', 'Deere', 345.67), ('MDT', 'Medtronic', 89.01), ('GE', 'General Electric', 89.01),
            ('SYK', 'Stryker', 234.56), ('TJX', 'TJX Companies', 89.01), ('BLK', 'BlackRock', 678.90),
            ('ADP', 'Automatic Data Processing', 245.67), ('MMM', '3M', 123.45), ('GILD', 'Gilead Sciences', 67.89),
            ('LRCX', 'Lam Research', 567.89), ('AMT', 'American Tower', 234.56), ('SHW', 'Sherwin-Williams', 234.56),
            ('MU', 'Micron Technology', 89.01), ('ELV', 'Elevance Health', 456.78), ('PYPL', 'PayPal', 234.56),
            ('TMUS', 'T-Mobile US', 145.67), ('ZTS', 'Zoetis', 167.89), ('REGN', 'Regeneron', 678.90),
            ('PGR', 'Progressive', 123.45), ('BSX', 'Boston Scientific', 56.78), ('C', 'Citigroup', 56.78),
            ('AON', 'Aon', 234.56), ('CL', 'Colgate-Palmolive', 78.90), ('CME', 'CME Group', 234.56),
            ('FI', 'Fiserv', 112.34), ('ITW', 'Illinois Tool Works', 234.56), ('HCA', 'HCA Healthcare', 234.56),
            ('PLD', 'Prologis', 123.45), ('APD', 'Air Products', 234.56), ('EQIX', 'Equinix', 678.90),
            ('WM', 'Waste Management', 156.78), ('GD', 'General Dynamics', 234.56), ('KLAC', 'KLA', 345.67),
            ('NSC', 'Norfolk Southern', 234.56), ('SLB', 'Schlumberger', 45.67), ('EMR', 'Emerson Electric', 89.01),
            ('PSA', 'Public Storage', 234.56), ('DUK', 'Duke Energy', 89.01), ('SO', 'Southern', 67.89),
            ('ICE', 'Intercontinental Exchange', 123.45), ('PNC', 'PNC Financial', 145.67), ('FCX', 'Freeport-McMoRan', 34.56),
            ('GM', 'General Motors', 34.56), ('F', 'Ford Motor', 12.34), ('UBER', 'Uber Technologies', 45.67),
            ('SHOP', 'Shopify', 67.89), ('SQ', 'Block', 78.90), ('ROKU', 'Roku', 56.78),
            ('SNAP', 'Snap', 12.34), ('TWTR', 'Twitter', 45.67), ('PINS', 'Pinterest', 23.45),
            ('ZM', 'Zoom Video', 89.01), ('DOCU', 'DocuSign', 78.90), ('ABNB', 'Airbnb', 89.45),
            ('COIN', 'Coinbase Global', 67.89), ('RBLX', 'Roblox', 34.56), ('HOOD', 'Robinhood Markets', 12.34),
            ('RIVN', 'Rivian Automotive', 23.45), ('LCID', 'Lucid Group', 8.90), ('PLTR', 'Palantir Technologies', 15.67),
            ('SNOW', 'Snowflake', 156.78), ('CRWD', 'CrowdStrike Holdings', 234.56), ('ZS', 'Zscaler', 145.67),
            ('OKTA', 'Okta', 78.90), ('DDOG', 'Datadog', 89.01), ('NET', 'Cloudflare', 67.89),
            ('TWLO', 'Twilio', 45.67), ('SPLK', 'Splunk', 123.45), ('WDAY', 'Workday', 234.56),
            ('VEEV', 'Veeva Systems', 189.01), ('TEAM', 'Atlassian', 156.78), ('NOW', 'ServiceNow', 567.89),
            ('PANW', 'Palo Alto Networks', 234.56), ('FTNT', 'Fortinet', 67.89), ('CHTR', 'Charter Communications', 345.67),
            ('CMCSA', 'Comcast', 45.67), ('T', 'AT&T', 18.90), ('SPOT', 'Spotify Technology', 123.45),
            ('MTCH', 'Match Group', 34.56), ('LYFT', 'Lyft', 12.34), ('DASH', 'DoorDash', 67.89),
            ('ETSY', 'Etsy', 78.90), ('EBAY', 'eBay', 45.67), ('TGT', 'Target', 123.45),
            ('LULU', 'Lululemon Athletica', 345.67), ('SBUX', 'Starbucks', 89.01), ('MCD', 'McDonald\'s', 234.56),
            ('YUM', 'Yum! Brands', 123.45), ('CMG', 'Chipotle Mexican Grill', 1567.89), ('DNKN', 'Dunkin\' Brands', 78.90),
            ('KHC', 'Kraft Heinz', 34.56), ('GIS', 'General Mills', 67.89), ('K', 'Kellogg', 56.78),
            ('CPB', 'Campbell Soup', 45.67), ('HSY', 'Hershey', 189.01), ('MDLZ', 'Mondelez International', 67.89),
            ('TSN', 'Tyson Foods', 56.78), ('HRL', 'Hormel Foods', 45.67), ('CAG', 'ConAgra Foods', 34.56),
            ('SJM', 'J.M. Smucker', 123.45), ('CLX', 'Clorox', 145.67), ('UL', 'Unilever', 56.78),
            ('KMB', 'Kimberly-Clark', 123.45), ('CHD', 'Church & Dwight', 89.01), ('EL', 'Estee Lauder', 234.56),
            ('COTY', 'Coty', 12.34), ('AVP', 'Avon Products', 8.90), ('REV', 'Revlon', 5.67),
            ('BMY', 'Bristol Myers Squibb', 67.89), ('BIIB', 'Biogen', 234.56), ('AMGN', 'Amgen', 234.56),
            ('VRTX', 'Vertex Pharmaceuticals', 345.67), ('CELG', 'Celgene', 89.01), ('MYL', 'Mylan', 23.45),
            ('TEVA', 'Teva Pharmaceutical', 12.34), ('AGN', 'Allergan', 189.01), ('IDXX', 'IDEXX Laboratories', 456.78),
            ('IQV', 'IQVIA Holdings', 234.56), ('EW', 'Edwards Lifesciences', 89.01), ('HOLX', 'Hologic', 67.89),
            ('VAR', 'Varian Medical Systems', 156.78), ('ALGN', 'Align Technology', 234.56), ('DXCM', 'DexCom', 345.67),
            ('ILMN', 'Illumina', 234.56), ('A', 'Agilent Technologies', 123.45), ('MKTX', 'MarketAxess Holdings', 345.67),
            ('MCO', 'Moody\'s', 234.56), ('MSCI', 'MSCI', 456.78), ('NDAQ', 'Nasdaq', 56.78),
            ('CBOE', 'Cboe Global Markets', 123.45), ('TRV', 'Travelers', 156.78), ('AIG', 'American International Group', 45.67),
            ('ALL', 'Allstate', 123.45), ('MET', 'MetLife', 56.78), ('PRU', 'Prudential Financial', 89.01),
            ('AFL', 'Aflac', 56.78), ('MA', 'Mastercard', 345.67), ('FIS', 'Fidelity National Information', 89.01),
            ('FISV', 'Fiserv', 112.34), ('GPN', 'Global Payments', 123.45), ('WU', 'Western Union', 12.34),
            ('WFC', 'Wells Fargo', 45.67), ('USB', 'U.S. Bancorp', 45.67), ('TFC', 'Truist Financial', 34.56),
            ('COF', 'Capital One Financial', 123.45), ('DFS', 'Discover Financial', 89.01), ('SYF', 'Synchrony Financial', 34.56),
            ('BK', 'Bank of New York Mellon', 45.67), ('STT', 'State Street', 67.89), ('NTRS', 'Northern Trust', 89.01),
            ('TROW', 'T. Rowe Price', 123.45), ('AMG', 'Affiliated Managers Group', 123.45), ('IVZ', 'Invesco', 23.45),
            ('BEN', 'Franklin Resources', 34.56), ('SCHW', 'Charles Schwab', 67.89), ('ETFC', 'E*TRADE Financial', 56.78),
            ('AMTD', 'TD Ameritrade', 45.67), ('COP', 'ConocoPhillips', 89.01), ('EOG', 'EOG Resources', 123.45),
            ('HAL', 'Halliburton', 34.56), ('BKR', 'Baker Hughes', 23.45), ('OXY', 'Occidental Petroleum', 56.78),
            ('DVN', 'Devon Energy', 45.67), ('FANG', 'Diamondback Energy', 123.45), ('MRO', 'Marathon Oil', 23.45),
            ('APA', 'APA', 34.56), ('HES', 'Hess', 89.01), ('VLO', 'Valero Energy', 123.45),
            ('MPC', 'Marathon Petroleum', 89.01), ('PSX', 'Phillips 66', 89.01), ('TSO', 'Tesoro', 67.89),
            ('KMI', 'Kinder Morgan', 18.90), ('EPD', 'Enterprise Products Partners', 23.45), ('ET', 'Energy Transfer', 12.34),
            ('OKE', 'ONEOK', 56.78), ('WMB', 'Williams', 34.56), ('TRP', 'TC Energy', 45.67),
            ('ENB', 'Enbridge', 45.67), ('EXC', 'Exelon', 45.67), ('XEL', 'Xcel Energy', 67.89),
            ('SRE', 'Sempra Energy', 123.45), ('PEG', 'Public Service Enterprise', 56.78), ('ED', 'Consolidated Edison', 78.90),
            ('FE', 'FirstEnergy', 34.56), ('AEP', 'American Electric Power', 89.01), ('PPL', 'PPL', 23.45),
            ('ES', 'Eversource Energy', 78.90), ('AWK', 'American Water Works', 145.67), ('WEC', 'WEC Energy Group', 89.01),
            ('CMS', 'CMS Energy', 56.78), ('DTE', 'DTE Energy', 123.45), ('NI', 'NiSource', 23.45),
            ('LNT', 'Alliant Energy', 56.78), ('ATO', 'Atmos Energy', 89.01), ('CNP', 'CenterPoint Energy', 23.45),
            ('NRG', 'NRG Energy', 34.56), ('AES', 'AES', 12.34), ('PCG', 'PG&E', 12.34),
            ('EIX', 'Edison International', 67.89), ('PNW', 'Pinnacle West Capital', 78.90), ('ETR', 'Entergy', 89.01),
            ('NEM', 'Newmont', 45.67), ('GOLD', 'Barrick Gold', 18.90), ('AEM', 'Agnico Eagle Mines', 45.67),
            ('KGC', 'Kinross Gold', 5.67), ('AA', 'Alcoa', 45.67), ('X', 'United States Steel', 23.45),
            ('NUE', 'Nucor', 123.45), ('STLD', 'Steel Dynamics', 89.01), ('RS', 'Reliance Steel & Aluminum', 156.78),
            ('CMC', 'Commercial Metals', 34.56), ('CLF', 'Cleveland-Cliffs', 12.34), ('MT', 'ArcelorMittal', 23.45),
            ('PKX', 'POSCO Holdings', 56.78), ('VALE', 'Vale', 12.34), ('RIO', 'Rio Tinto', 67.89),
            ('BHP', 'BHP Group', 56.78), ('SCCO', 'Southern Copper', 67.89), ('CMI', 'Cummins', 234.56),
            ('ETN', 'Eaton', 156.78), ('PH', 'Parker-Hannifin', 234.56), ('ROK', 'Rockwell Automation', 234.56),
            ('DOV', 'Dover', 123.45), ('FLS', 'Flowserve', 34.56), ('IR', 'Ingersoll Rand', 45.67),
            ('XYL', 'Xylem', 89.01), ('IEX', 'IDEX', 189.01), ('FTV', 'Fortive', 67.89),
            ('ROP', 'Roper Technologies', 456.78), ('AME', 'AMETEK', 123.45), ('TEX', 'Terex', 34.56),
            ('PWR', 'Quanta Services', 123.45), ('PCAR', 'PACCAR', 89.01), ('FDX', 'FedEx', 234.56),
            ('DAL', 'Delta Air Lines', 34.56), ('UAL', 'United Airlines Holdings', 45.67), ('AAL', 'American Airlines', 12.34),
            ('LUV', 'Southwest Airlines', 34.56), ('JBLU', 'JetBlue Airways', 8.90), ('ALK', 'Alaska Air Group', 45.67),
            ('SAVE', 'Spirit Airlines', 12.34), ('HA', 'Hawaiian Holdings', 8.90), ('SKYW', 'SkyWest', 34.56),
            ('MESA', 'Mesa Air Group', 5.67), ('RYAAY', 'Ryanair Holdings', 89.01), ('LCC', 'US Airways Group', 23.45),
            ('BA', 'Boeing', 189.01), ('LMT', 'Lockheed Martin', 456.78), ('NOC', 'Northrop Grumman', 456.78),
            ('LHX', 'L3Harris Technologies', 189.01), ('TXT', 'Textron', 67.89), ('HII', 'Huntington Ingalls Industries', 234.56),
            ('KTOS', 'Kratos Defense', 12.34), ('LDOS', 'Leidos Holdings', 89.01), ('CACI', 'CACI International', 234.56),
            ('SAIC', 'Science Applications', 89.01), ('MAR', 'Marriott International', 156.78), ('HLT', 'Hilton Worldwide Holdings', 123.45),
            ('H', 'Hyatt Hotels', 89.01), ('IHG', 'InterContinental Hotels', 67.89), ('WH', 'Wyndham Hotels & Resorts', 67.89),
            ('CHH', 'Choice Hotels', 123.45), ('EXPE', 'Expedia Group', 89.01), ('TRIP', 'TripAdvisor', 23.45),
            ('NCLH', 'Norwegian Cruise Line', 12.34), ('CCL', 'Carnival', 8.90), ('RCL', 'Royal Caribbean', 67.89),
            ('DRI', 'Darden Restaurants', 123.45), ('EAT', 'Brinker International', 34.56), ('TXRH', 'Texas Roadhouse', 89.01),
            ('BLMN', 'Bloomin\' Brands', 23.45), ('DIN', 'DineEquity', 67.89), ('CAKE', 'Cheesecake Factory', 34.56),
            ('PLAY', 'Dave & Buster\'s Entertainment', 34.56), ('PLNT', 'Planet Fitness', 67.89), ('LTH', 'Life Time Group', 12.34),
            ('MSGS', 'Madison Square Garden Sports', 189.01), ('NKLA', 'Nikola', 5.67), ('GOEV', 'Canoo', 2.34),
            ('RIDE', 'Lordstown Motors', 1.23), ('WKHS', 'Workhorse Group', 3.45), ('HYLN', 'Hyliion Holdings', 2.34),
            ('FSR', 'Fisker', 5.67), ('ARVL', 'Arrival', 1.23), ('CHPT', 'ChargePoint Holdings', 8.90),
            ('BLNK', 'Blink Charging', 12.34), ('EVGO', 'EVgo', 3.45), ('VLTA', 'Volta', 1.23),
            ('QS', 'QuantumScape', 8.90), ('SLDP', 'Solid Power', 3.45), ('STEM', 'Stem', 5.67),
            ('ENPH', 'Enphase Energy', 123.45), ('SEDG', 'SolarEdge Technologies', 234.56), ('SPWR', 'SunPower', 12.34),
            ('FSLR', 'First Solar', 89.01), ('RUN', 'Sunrun', 23.45), ('NOVA', 'Sunnova Energy', 12.34),
            ('CSIQ', 'Canadian Solar', 34.56), ('JKS', 'JinkoSolar Holding', 45.67), ('TSL', 'Trina Solar', 23.45),
            ('MAXN', 'Maxeon Solar Technologies', 8.90), ('ARRY', 'Array Technologies', 12.34), ('BEPC', 'Brookfield Renewable', 34.56),
            ('BEP', 'Brookfield Renewable Partners', 23.45), ('CWEN', 'Clearway Energy', 23.45), ('AY', 'Atlantica Sustainable', 23.45),
            ('PEGI', 'Pattern Energy Group', 23.45), ('TERP', 'TerraForm Power', 23.45), ('CAFD', 'Clearbridge Energy', 23.45),
            ('HASI', 'Hannon Armstrong', 34.56), ('GPRE', 'Green Plains', 12.34), ('REX', 'REX American Resources', 89.01),
            ('BIOX', 'Bioceres Crop Solutions', 8.90), ('AMRS', 'Amyris', 2.34), ('GEVO', 'Gevo', 1.23),
            ('REGI', 'Renewable Energy Group', 45.67), ('CLNE', 'Clean Energy Fuels', 3.45), ('PLUG', 'Plug Power', 8.90),
            ('FCEL', 'FuelCell Energy', 2.34), ('BLDP', 'Ballard Power Systems', 3.45), ('BE', 'Bloom Energy', 12.34),
            ('HYGS', 'Hydrogen Generator Solutions', 5.67), ('HYMC', 'Hycroft Mining', 1.23), ('TELL', 'Tellurian', 2.34),
            ('LNG', 'Cheniere Energy', 156.78), ('NEXT', 'NextDecade', 3.45), ('GLNG', 'Golar LNG', 23.45),
            ('FLNG', 'FLEX LNG', 34.56), ('EQNR', 'Equinor ASA', 34.56), ('SU', 'Suncor Energy', 34.56),
            ('CNQ', 'Canadian Natural Resources', 56.78), ('IMO', 'Imperial Oil', 45.67), ('CVE', 'Cenovus Energy', 12.34),
            ('MEG', 'MEG Energy', 8.90), ('WCP', 'Whitecap Resources', 5.67), ('ARX', 'ARC Resources', 12.34),
            ('TOU', 'Tourmaline Oil', 45.67), ('POU', 'Paramount Resources', 23.45), ('BTE', 'Baytex Energy', 3.45),
            ('CPG', 'Crescent Point Energy', 5.67), ('ERF', 'Enerplus', 8.90), ('TVE', 'Tamarack Valley Energy', 2.34),
            ('SGY', 'Surge Energy', 1.23), ('BNE', 'Bonterra Energy', 2.34), ('PIPE', 'Pipelife Holdings', 12.34),
            ('ENS', 'EnerCare', 8.90), ('KEY', 'KeyCorp', 12.34), ('RF', 'Regions Financial', 18.90),
            ('FITB', 'Fifth Third Bancorp', 34.56), ('HBAN', 'Huntington Bancshares', 12.34), ('CFG', 'Citizens Financial Group', 34.56),
            ('MTB', 'M&T Bank', 145.67), ('STI', 'SunTrust Banks', 67.89), ('BBT', 'BB&T', 45.67),
            ('ZION', 'Zions Bancorporation', 45.67), ('CMA', 'Comerica', 67.89), ('PBCT', 'People\'s United Financial', 12.34),
            ('SNV', 'Synovus Financial', 34.56), ('FCNCA', 'First Citizens BancShares', 1234.56), ('WAL', 'Western Alliance Bancorporation', 67.89),
            ('PACW', 'PacWest Bancorp', 23.45), ('SBNY', 'Signature Bank', 189.01), ('SIVB', 'SVB Financial Group', 234.56),
            ('FRC', 'First Republic Bank', 123.45), ('EWBC', 'East West Bancorp', 67.89), ('CIT', 'CIT Group', 45.67),
            ('ALLY', 'Ally Financial', 34.56), ('LC', 'LendingClub', 8.90), ('UPST', 'Upstart Holdings', 23.45),
            ('AFRM', 'Affirm Holdings', 12.34), ('SOFI', 'SoFi Technologies', 5.67), ('OPEN', 'Opendoor Technologies', 3.45),
            ('RKT', 'Rocket Companies', 8.90), ('UWMC', 'UWM Holdings', 3.45), ('GHVI', 'Gores Holdings VI', 9.90),
            ('CLOV', 'Clover Health Investments', 2.34), ('WISH', 'ContextLogic', 1.23), ('SKLZ', 'Skillz', 1.23),
            ('DKNG', 'DraftKings', 12.34), ('PENN', 'Penn National Gaming', 23.45), ('CZR', 'Caesars Entertainment', 45.67),
            ('MGM', 'MGM Resorts International', 34.56), ('WYNN', 'Wynn Resorts', 89.01), ('LVS', 'Las Vegas Sands', 45.67),
            ('MLCO', 'Melco Resorts & Entertainment', 8.90), ('BYD', 'Boyd Gaming', 56.78), ('ERI', 'Eldorado Resorts', 67.89),
            ('CHDN', 'Churchill Downs', 234.56), ('GDEN', 'Golden Entertainment', 34.56), ('EVRI', 'Everi Holdings', 12.34),
            ('AGS', 'PlayAGS', 5.67), ('SGMS', 'Scientific Games', 67.89), ('IGT', 'International Game Technology', 23.45),
            ('LNW', 'Light & Wonder', 45.67), ('ACEL', 'Accel Entertainment', 8.90), ('ACNB', 'ACNB', 23.45),
            ('TOWN', 'TowneBank', 23.45), ('HOPE', 'Hope Bancorp', 12.34), ('BANF', 'BancFirst', 89.01),
            ('FULT', 'Fulton Financial', 12.34), ('WSFS', 'WSFS Financial', 45.67), ('UMBF', 'UMB Financial', 89.01),
            ('CBSH', 'Commerce Bancshares', 67.89), ('BOH', 'Bank of Hawaii', 67.89), ('FFIN', 'First Financial Bankshares', 45.67),
            ('TCBI', 'Texas Capital Bancshares', 56.78), ('IBOC', 'International Bancshares', 45.67), ('SFNC', 'Simmons First National', 23.45),
            ('OZRK', 'Bank of the Ozarks', 34.56), ('GBCI', 'Glacier Bancorp', 45.67), ('WAFD', 'Washington Federal', 34.56),
            ('COLB', 'Columbia Banking System', 23.45), ('BPOP', 'Popular', 67.89), ('FHN', 'First Horizon National', 12.34),
            ('BOKF', 'BOK Financial', 89.01), ('ONB', 'Old National Bancorp', 12.34), ('VLY', 'Valley National Bancorp', 8.90),
            ('PFS', 'Provident Financial Services', 18.90), ('NYCB', 'New York Community Bancorp', 8.90), ('FBNC', 'First Bancorp', 34.56),
            ('BANC', 'Banc of California', 12.34), ('PPBI', 'Pacific Premier Bancorp', 23.45), ('CVBF', 'CVB Financial', 18.90),
            ('TCBK', 'TriCo Bancshares', 34.56), ('HWBK', 'Hawthorn Bancshares', 23.45), ('RBCAA', 'Republic Bancorp', 45.67),
            ('HTLF', 'Heartland Financial USA', 45.67), ('MBIN', 'Merchants Bancorp', 23.45), ('CATY', 'Cathay General Bancorp', 34.56),
            ('PFBC', 'Preferred Bank', 67.89), ('EGBN', 'Eagle Bancorp', 23.45), ('WASH', 'Washington Trust Bancorp', 45.67),
            ('INDB', 'Independent Bank', 67.89), ('BRKL', 'Brookline Bancorp', 12.34), ('CATC', 'Cambridge Bancorp', 89.01),
            ('NBTB', 'NBT Bancorp', 34.56), ('TRMK', 'Trustmark', 23.45), ('UBSI', 'United Bankshares', 34.56),
            ('SBCF', 'Seacoast Banking', 23.45), ('CHCO', 'City Holding', 67.89), ('FMAO', 'Farmers & Merchants Bancorp', 567.89),
            ('HAFC', 'Hanmi Financial', 18.90), ('PFIS', 'Peoples Financial Services', 45.67), ('CCBG', 'Capital City Bank Group', 23.45),
            ('CZWI', 'Citizens Community Bancorp', 12.34), ('FRAF', 'Franklin Financial Network', 23.45), ('GSBC', 'Great Southern Bancorp', 56.78),
            ('HTBI', 'HomeTrust Bancshares', 23.45), ('IBCP', 'Independent Bank', 18.90), ('LKFN', 'Lakeland Financial', 67.89),
            ('MBWM', 'Mercantile Bank', 34.56), ('NRIM', 'Northrim BanCorp', 34.56), ('OVLY', 'Oak Valley Bancorp', 12.34),
            ('PBHC', 'Pathward Financial', 45.67), ('QCRH', 'QCR Holdings', 45.67), ('RBCN', 'Rubicon Technology', 1.23),
            ('SMBC', 'Southern Missouri Bancorp', 45.67), ('THFF', 'First Financial', 34.56), ('UVSP', 'Univest Financial', 23.45),
            ('WABC', 'Westamerica Bancorporation', 56.78), ('YORW', 'York Water', 45.67), ('ZUMZ', 'Zumiez', 23.45),
            ('ZYXI', 'Zynex', 8.90), ('ZYNE', 'Zynerba Pharmaceuticals', 2.34), ('ZVIA', 'Zevia PBC', 3.45),
            ('ZVRA', 'Zevra Therapeutics', 5.67), ('ZWRK', 'Z-Work Acquisition', 9.90), ('ZXYZ', 'ZXYZ', 12.34),
            ('ZYAD', 'Zyad Holdings', 8.90), ('ZLAB', 'Zai Lab', 23.45), ('ZEAL', 'Zealand Pharma A/S', 12.34),
            ('ZBRA', 'Zebra Technologies', 234.56), ('ZCAR', 'Zcar', 5.67), ('ZDGE', 'Zedge', 3.45),
            ('ZETA', 'Zeta Global Holdings', 8.90), ('ZEUS', 'Olympic Steel', 23.45), ('ZFOX', 'ZeroFox Holdings', 2.34),
            ('ZGMI', 'Zoominfo Technologies', 12.34), ('ZHNE', 'Zhone Technologies', 1.23), ('ZIGI', 'Zigi Social', 0.89),
            ('ZIMV', 'ZimVie', 12.34), ('ZINC', 'Zinc8 Energy Solutions', 0.45), ('ZIOP', 'ZIOPHARM Oncology', 1.23),
            ('ZIXI', 'ZIXI', 8.90), ('ZKIN', 'ZK International Group', 0.23), ('ZLCS', 'Zalicus', 0.12),
            ('ZMRK', 'Zmark', 2.34), ('ZNWAA', 'Zion Oil & Gas', 0.45), ('ZOMD', 'ZOOM+Care', 5.67),
            ('ZOON', 'Zoomcar Holdings', 1.23), ('ZPTA', 'Zapata Computing Holdings', 3.45), ('ZROZ', 'PIMCO 25+ Year Zero Coupon', 89.01),
            ('ZSAN', 'Zosano Pharma', 0.12), ('ZTEK', 'Zentek', 1.23), ('ZURA', 'Zura Bio', 8.90),
            ('ZUTR', 'Zuora', 8.90), ('ZVSA', 'ZyVersa Therapeutics', 2.34),
            ('AABA', 'Altaba Inc.', 45.67), ('AACG', 'ATA Creativity Global', 2.34), ('AACI', 'Armada Acquisition Corp.', 9.90),
            ('AADR', 'AdvisorShares Dorsey Wright ADR ETF', 45.67), ('AAIC', 'Arlington Asset Investment Corp.', 3.45),
            ('AAIN', 'Arlington Asset Investment Corp.', 3.45), ('AAMC', 'Altisource Asset Management Corp.', 12.34),
            ('AAME', 'Atlantic American Corp.', 2.34), ('AAOI', 'Applied Optoelectronics Inc.', 5.67),
            ('AAON', 'AAON Inc.', 67.89), ('AAWW', 'Atlas Air Worldwide Holdings', 89.01),
            ('AAXJ', 'iShares MSCI All Country Asia ex Japan ETF', 78.90), ('ABCB', 'Ameris Bancorp', 45.67),
            ('ABCL', 'AbCellera Biologics Inc.', 8.90), ('ABCM', 'Abcam plc', 23.45), ('ABEO', 'Abeona Therapeutics Inc.', 1.23),
            ('ABEV', 'Ambev S.A.', 2.34), ('ABIO', 'ARCA biopharma Inc.', 3.45), ('ABMD', 'Abiomed Inc.', 345.67),
            ('ABOS', 'Acumen Pharmaceuticals Inc.', 5.67), ('ABSI', 'Absci Corp.', 4.56),
            ('ABST', 'Absolute Software Corp.', 12.34), ('ABTX', 'Allegiance Bancshares Inc.', 34.56),
            ('ABUS', 'Arbutus Biopharma Corp.', 3.45), ('ABVC', 'ABVC BioPharma Inc.', 1.23), ('ACAD', 'ACADIA Pharmaceuticals Inc.', 23.45),
            ('ACAH', 'Atlantic Coastal Acquisition Corp.', 9.90), ('ACAM', 'ACAM Partners Acquisition Corp.', 9.90),
            ('ACAT', 'Arctic Cat Inc.', 45.67), ('ACAX', 'Alset Capital Acquisition Corp.', 9.90),
            ('ACBA', 'Ace Global Business Acquisition Ltd.', 9.90), ('ACCD', 'Accolade Inc.', 12.34),
            ('ACCO', 'ACCO Brands Corp.', 8.90), ('ACDC', 'ProFrac Holding Corp.', 12.34), ('ACDX', 'AcelRx Pharmaceuticals Inc.', 1.23),
            ('ACET', 'Adicet Bio Inc.', 2.34), ('ACGL', 'Arch Capital Group Ltd.', 67.89), ('ACGN', 'Aceragen Inc.', 3.45),
            ('ACHC', 'Acadia Healthcare Co. Inc.', 78.90), ('ACHL', 'Achilles Therapeutics plc', 2.34),
            ('ACHV', 'Achieve Life Sciences Inc.', 5.67), ('ACIA', 'Acacia Communications Inc.', 67.89),
            ('ACIU', 'AC Immune SA', 4.56), ('ACLX', 'Arcellx Inc.', 23.45), ('ACLS', 'Axcelis Technologies Inc.', 89.01),
            ('ACMR', 'ACM Research Inc.', 23.45), ('ACOR', 'Acorda Therapeutics Inc.', 1.23),
            ('ACRS', 'Aclaris Therapeutics Inc.', 12.34), ('ACRX', 'AcelRx Pharmaceuticals Inc.', 1.23),
            ('ACST', 'Acasti Pharma Inc.', 0.45), ('ACTG', 'Acacia Research Corp.', 4.56), ('ACTT', 'Act II Global Acquisition Corp.', 9.90),
            ('ACTU', 'Acme United Corp.', 45.67), ('ACVA', 'ACV Auctions Inc.', 12.34), ('ACXM', 'Acxiom Corp.', 23.45),
            ('ADAP', 'Adaptimmune Therapeutics plc', 2.34), ('ADCT', 'ADC Therapeutics SA', 5.67),
            ('ADER', ' 26 Capital Acquisition Corp.', 9.90), ('ADES', 'Advanced Emissions Solutions Inc.', 8.90),
            ('ADEX', 'Adit EdTech Acquisition Corp.', 9.90), ('ADGI', 'Adagio Therapeutics Inc.', 1.23),
            ('ADIL', 'Adial Pharmaceuticals Inc.', 2.34), ('ADMA', 'ADMA Biologics Inc.', 5.67), ('ADMP', 'Adamis Pharmaceuticals Corp.', 0.89),
            ('ADMS', 'Adamas Pharmaceuticals Inc.', 3.45), ('ADMT', 'ADM Tronics Unlimited Inc.', 1.23),
            ('ADNT', 'Adient plc', 34.56), ('ADOC', 'Edoc Acquisition Corp.', 9.90),
            ('ADPT', 'Adaptive Biotechnologies Corp.', 8.90), ('ADRA', 'Adara Acquisition Corp.', 9.90),
            ('ADRO', 'Aduro Biotech Inc.', 1.23), ('ADSK', 'Autodesk Inc.', 234.56), ('ADTH', 'AdTheorent Holding Co. Inc.', 2.34),
            ('ADTN', 'ADTRAN Inc.', 23.45), ('ADTX', 'Aditxt Inc.', 1.23), ('ADUS', 'Addus HomeCare Corp.', 89.01),
            ('ADV', 'Advantage Solutions Inc.', 3.45), ('ADVM', 'Adverum Biotechnologies Inc.', 2.34),
            ('ADVS', 'Advent Software Inc.', 45.67), ('ADXN', 'Addex Therapeutics Ltd.', 1.23), ('ADXS', 'Advaxis Inc.', 0.45),
            ('AEAE', 'AltEnergy Acquisition Corp.', 9.90), ('AEHR', 'Aehr Test Systems', 23.45), ('AEI', 'Alset EHome International Inc.', 2.34),
            ('AEIS', 'Advanced Energy Industries Inc.', 89.01), ('AEMD', 'Aethlon Medical Inc.', 1.23),
            ('AENT', 'Alliance Entertainment Holding Corp.', 2.34), ('AERI', 'Aerie Pharmaceuticals Inc.', 8.90),
            ('AESE', 'Allied Esports Entertainment Inc.', 1.23), ('AESR', 'Aesculap Inc.', 45.67), ('AEVA', 'Aeva Technologies Inc.', 3.45),
            ('AEYE', 'AudioEye Inc.', 12.34), ('AEZS', 'AEterna Zentaris Inc.', 0.89), ('AFAR', 'Aura FAT Projects Acquisition Corp.', 9.90),
            ('AFBI', 'Affinity Bancshares Inc.', 23.45), ('AFCG', 'AFC Gamma Inc.', 34.56), ('AFIB', 'Acutus Medical Inc.', 2.34),
            ('AFIN', 'American Finance Trust Inc.', 8.90), ('AFMD', 'Affimed N.V.', 3.45), ('AFRI', 'Forafric Global PLC', 1.23),
            ('AFYA', 'Afya Ltd.', 23.45), ('AGAE', 'Allied Gaming & Entertainment Inc.', 2.34),
            ('AGAN', 'Argan Inc.', 45.67), ('AGBA', 'AGBA Group Holding Ltd.', 1.23), ('AGCO', 'AGCO Corp.', 123.45),
            ('AGEN', 'Agenus Inc.', 2.34), ('AGFS', 'AgroFresh Solutions Inc.', 1.23), ('AGFY', 'Agrify Corp.', 3.45),
            ('AGIO', 'Agios Pharmaceuticals Inc.', 34.56), ('AGLE', 'Aeglea BioTherapeutics Inc.', 2.34),
            ('AGMH', 'AGM Group Holdings Inc.', 1.23), ('AGNC', 'AGNC Investment Corp.', 12.34),
            ('AGRI', 'AgriFORCE Growing Systems Ltd.', 1.23), ('AGRO', 'Adecoagro S.A.', 8.90), ('AGRX', 'Agile Therapeutics Inc.', 0.89),
            ('AGSY', 'AGS-Health Ltd.', 2.34), ('AGTC', 'Applied Genetic Technologies Corp.', 1.23),
            ('AGTI', 'Agiliti Inc.', 23.45), ('AGYS', 'Agilysys Inc.', 67.89), ('AHCO', 'AdaptHealth Corp.', 23.45),
            ('AHG', 'Akso Health Group ADS', 2.34), ('AHI', 'Advanced Human Imaging Ltd.', 1.23),
            ('AHPI', 'Allied Healthcare Products Inc.', 2.34), ('AHRN', 'Ahren Acquisition Corp.', 9.90),
            ('AIHS', 'Senmiao Technology Ltd.', 1.23), ('AIMC', 'Altra Industrial Motion Corp.', 56.78),
            ('AINC', 'Ashford Inc.', 8.90), ('AINV', 'Apollo Investment Corp.', 12.34), ('AIR', 'AAR Corp.', 45.67),
            ('AIRG', 'Airgain Inc.', 8.90), ('AIRI', 'Air Industries Group', 1.23), ('AIRS', 'AirSculpt Technologies Inc.', 5.67),
            ('AIRT', 'Air T Inc.', 23.45), ('AIRTP', 'Air T Inc.', 23.45), ('AISP', 'Airship AI Holdings Inc.', 2.34),
            ('AIT', 'Applied Industrial Technologies Inc.', 123.45), ('AIV', 'Apartment Investment and Management Co.', 6.78),
            ('AIXI', 'XIAO-I Corp.', 1.23), ('AIZN', 'Assurant Inc.', 145.67), ('AJG', 'Arthur J. Gallagher & Co.', 189.01),
            ('AJRD', 'Aerojet Rocketdyne Holdings Inc.', 45.67), ('AJX', 'Great Ajax Corp.', 8.90),
            ('AKAM', 'Akamai Technologies Inc.', 89.01), ('AKAN', 'Akanda Corp.', 1.23), ('AKBA', 'Akebia Therapeutics Inc.', 0.89),
            ('AKRO', 'Akero Therapeutics Inc.', 23.45), ('AKTS', 'Akoustis Technologies Inc.', 2.34),
            ('AKTX', 'Akari Therapeutics plc', 1.23), ('AKU', 'Akumin Inc.', 2.34), ('AKYA', 'Akoya Biosciences Inc.', 8.90),
            ('ALAB', 'Astera Labs Inc.', 45.67), ('ALAR', 'Alarum Technologies Ltd.', 3.45), ('ALBT', 'Avalon GloboCare Corp.', 1.23),
            ('ALCC', 'AltC Acquisition Corp.', 9.90), ('ALCE', 'Alterity Therapeutics Ltd.', 1.23),
            ('ALCO', 'Alico Inc.', 23.45), ('ALDX', 'Aldeyra Therapeutics Inc.', 5.67), ('ALEC', 'Alector Inc.', 8.90),
            ('ALGM', 'Allegro MicroSystems Inc.', 23.45), ('ALGS', 'Aligos Therapeutics Inc.', 2.34), ('ALGT', 'Allegiant Travel Co.', 67.89),
            ('ALHC', 'Alignment Healthcare Inc.', 8.90), ('ALIM', 'Alimera Sciences Inc.', 5.67),
            ('ALIT', 'Alight Inc.', 8.90), ('ALJJ', 'ALJ Regional Holdings Inc.', 1.23), ('ALKS', 'Alkermes plc', 23.45),
            ('ALKT', 'Alkami Technology Inc.', 12.34), ('ALLE', 'Allegion plc', 123.45),
            ('ALLG', 'Allego N.V.', 2.34), ('ALLK', 'Allakos Inc.', 3.45), ('ALLO', 'Allogene Therapeutics Inc.', 8.90),
            ('ALLR', 'Allarity Therapeutics Inc.', 1.23), ('ALLT', 'Allot Ltd.', 3.45),
            ('ALMS', 'Alumis Inc.', 12.34), ('ALNT', 'Allient Inc.', 23.45), ('ALNY', 'Alnylam Pharmaceuticals Inc.', 189.01),
            ('ALOT', 'AstroNova Inc.', 12.34), ('ALPN', 'Alpine Immune Sciences Inc.', 8.90),
            ('ALPP', 'Alpine 4 Holdings Inc.', 2.34), ('ALPS', 'Alpine Summit Energy Partners Inc.', 12.34),
            ('ALRM', 'Alarm.com Holdings Inc.', 67.89), ('ALRN', 'Aileron Therapeutics Inc.', 1.23),
            ('ALRS', 'Alerus Financial Corp.', 23.45), ('ALSA', 'Alpha Star Acquisition Corp.', 9.90),
            ('ALSK', 'Alaska Communications Systems Group Inc.', 3.45), ('ALSN', 'Allison Transmission Holdings Inc.', 45.67),
            ('ALT', 'Altimmune Inc.', 8.90), ('ALTG', 'Alta Equipment Group Inc.', 12.34),
            ('ALTI', 'AlTi Global Inc.', 8.90), ('ALTM', 'Arcadium Lithium plc', 4.56), ('ALTR', 'Altair Engineering Inc.', 67.89),
            ('ALTS', 'ALT5 Sigma Corp.', 2.34), ('ALTU', 'Altitude Acquisition Corp.', 9.90),
            ('ALTX', 'Altex Industries Inc.', 1.23), ('ALV', 'Autoliv Inc.', 89.01), ('ALVO', 'Alvotech', 12.34),
            ('ALVR', 'AlloVir Inc.', 3.45), ('ALXO', 'ALX Oncology Holdings Inc.', 8.90), ('ALZN', 'Alzamend Neuro Inc.', 1.23),
            ('AMAL', 'Amalgamated Financial Corp.', 23.45), ('AMAM', 'Ambrx Biopharma Inc.', 5.67),
            ('AMAO', 'American Acquisition Opportunity Inc.', 9.90), ('AMAT', 'Applied Materials Inc.', 123.45),
            ('AMAX', 'dMY Technology Group Inc. IV', 9.90), ('AMBA', 'Ambarella Inc.', 45.67),
            ('AMBC', 'Ambac Financial Group Inc.', 12.34), ('AMBO', 'Ambow Education Holding Ltd.', 1.23),
            ('AMBP', 'Ardagh Metal Packaging S.A.', 3.45), ('AMC', 'AMC Entertainment Holdings Inc.', 4.56),
            ('AMCR', 'Amcor plc', 12.34), ('AMCX', 'AMC Networks Inc.', 23.45), ('AMD', 'Advanced Micro Devices Inc.', 89.01),
            ('AMED', 'Amedisys Inc.', 89.01), ('AMEH', 'Apollo Medical Holdings Inc.', 34.56),
            ('AMHC', 'AmeriHome Corp.', 2.34), ('AMIX', 'Autonomix Medical Inc.', 1.23),
            ('AMKR', 'Amkor Technology Inc.', 23.45), ('AMLI', 'American Lithium Corp.', 1.23),
            ('AMLX', 'Amylyx Pharmaceuticals Inc.', 12.34), ('AMN', 'AMN Healthcare Services Inc.', 89.01),
            ('AMNB', 'American National Bankshares Inc.', 34.56), ('AMOT', 'Allied Motion Technologies Inc.', 23.45),
            ('AMPE', 'Ampio Pharmaceuticals Inc.', 1.23), ('AMPG', 'AmpliTech Group Inc.', 2.34),
            ('AMPH', 'Amphastar Pharmaceuticals Inc.', 45.67), ('AMPL', 'Amplitude Inc.', 8.90),
            ('AMPS', 'Altus Power Inc.', 4.56), ('AMPX', 'Amplius Biopharmaceuticals Inc.', 2.34),
            ('AMPY', 'Amplify Energy Corp.', 3.45), ('AMR', 'Alpha Metallurgical Resources Inc.', 234.56),
            ('AMRC', 'Ameresco Inc.', 45.67), ('AMRH', 'Ameri Holdings Inc.', 1.23), ('AMRK', 'A-Mark Precious Metals Inc.', 23.45),
            ('AMRN', 'Amarin Corp. plc', 1.23), ('AMRX', 'Amneal Pharmaceuticals Inc.', 3.45),
            ('AMS', 'American Shared Hospital Services', 3.45), ('AMSC', 'American Superconductor Corp.', 12.34),
            ('AMSF', 'AMERISAFE Inc.', 56.78), ('AMST', 'Amesite Inc.', 1.23), ('AMSWA', 'American Software Inc.', 12.34),
            ('AMTB', 'Amerant Bancorp Inc.', 23.45), ('AMTI', 'Applied Molecular Transport Inc.', 1.23),
            ('AMTM', 'Amentum Holdings Inc.', 23.45), ('AMTX', 'Aemetis Inc.', 8.90), ('AMWD', 'American Woodmark Corp.', 89.01),
            ('AMWL', 'American Well Corp.', 3.45), ('AMX', 'America Movil S.A.B. de C.V.', 18.90),
            ('AN', 'AutoNation Inc.', 123.45), ('ANAB', 'AnaptysBio Inc.', 23.45),
            ('ANDE', 'Andersons Inc.', 45.67), ('ANEB', 'Anebulo Pharmaceuticals Inc.', 2.34),
            ('ANET', 'Arista Networks Inc.', 234.56), ('ANF', 'Abercrombie & Fitch Co.', 123.45),
            ('ANGH', 'Anghami Inc.', 1.23), ('ANGI', 'Angi Inc.', 2.34), ('ANGO', 'AngioDynamics Inc.', 8.90),
            ('ANIK', 'Anika Therapeutics Inc.', 23.45), ('ANIP', 'ANI Pharmaceuticals Inc.', 56.78),
            ('ANIX', 'Anixa Biosciences Inc.', 2.34), ('ANL', 'Adlai Nortye Ltd.', 1.23), ('ANNX', 'Annexon Inc.', 3.45),
            ('ANRO', 'Alto Neuroscience Inc.', 5.67), ('ANSS', 'ANSYS Inc.', 234.56), ('ANTE', 'AirNet Technology Inc.', 1.23),
            ('ANTM', 'Anthem Inc.', 456.78), ('ANY', 'Sphere 3D Corp.', 1.23), ('AOGO', 'Arogo Capital Acquisition Corp.', 9.90),
            ('AOMR', 'Angel Oak Mortgage REIT Inc.', 12.34), ('AORT', 'Artivion Inc.', 23.45),
            ('AOS', 'A. O. Smith Corp.', 67.89), ('AOSL', 'Alpha and Omega Semiconductor Ltd.', 23.45),
            ('AOUT', 'American Outdoor Brands Inc.', 12.34), ('APAC', 'StoneBridge Acquisition Corp.', 9.90),
            ('APAM', 'Artisan Partners Asset Management Inc.', 45.67), ('APCA', 'AP Acquisition Corp.', 9.90),
            ('APCX', 'AppTech Payments Corp.', 2.34), ('APDN', 'Applied DNA Sciences Inc.', 1.23),
            ('APEI', 'American Public Education Inc.', 23.45), ('APEN', 'Apollo Endosurgery Inc.', 8.90),
            ('APG', 'APi Group Corp.', 34.56), ('APGE', 'Apogee Enterprises Inc.', 45.67),
            ('APH', 'Amphenol Corp.', 89.01), ('APHE', 'Aphelion Capital Corp.', 9.90), ('API', 'Agora Inc.', 3.45),
            ('APLD', 'Applied Blockchain Inc.', 2.34), ('APLE', 'Apple Hospitality REIT Inc.', 16.78),
            ('APLM', 'Apollomics Inc.', 1.23), ('APLS', 'Apellis Pharmaceuticals Inc.', 45.67),
            ('APLT', 'Applied Therapeutics Inc.', 3.45), ('APM', 'Aptorum Group Ltd.', 1.23), ('APN', 'Apeiron Capital Investment Corp.', 9.90),
            ('APO', 'Apollo Global Management Inc.', 89.01), ('APOG', 'Apogee Enterprises Inc.', 45.67),
            ('APP', 'AppLovin Corp.', 45.67), ('APPF', 'AppFolio Inc.', 123.45), ('APPN', 'Appian Corp.', 34.56),
            ('APPS', 'Digital Turbine Inc.', 23.45), ('APRE', 'Aprea Therapeutics Inc.', 2.34),
            ('APTS', 'Preferred Apartment Communities Inc.', 12.34), ('APTV', 'Aptiv PLC', 89.01),
            ('APVO', 'Aptevo Therapeutics Inc.', 1.23), ('APWC', 'Asia Pacific Wire & Cable Corp.', 3.45),
            ('APXI', 'APx Acquisition Corp. I', 9.90), ('APYX', 'Apyx Medical Corp.', 2.34), ('AQB', 'AquaBounty Technologies Inc.', 1.23),
            ('AQMS', 'Aqua Metals Inc.', 1.23), ('AQN', 'Algonquin Power & Utilities Corp.', 5.67),
            ('AQST', 'Aquestive Therapeutics Inc.', 3.45), ('AQUA', 'Evoqua Water Technologies Corp.', 34.56),
            ('AR', 'Antero Resources Corp.', 23.45), ('ARAV', 'Aravive Inc.', 2.34), ('ARAY', 'Accuray Inc.', 2.34),
            ('ARBB', 'ARB IOT Group Ltd.', 1.23), ('ARBE', 'Arbe Robotics Ltd.', 2.34), ('ARBK', 'Argo Blockchain plc', 1.23),
            ('ARC', 'ARC Document Solutions Inc.', 2.34), ('ARCB', 'ArcBest Corp.', 89.01), ('ARCC', 'Ares Capital Corp.', 20.34),
            ('ARCE', 'Arco Platform Ltd.', 12.34), ('ARCH', 'Arch Resources Inc.', 123.45), ('ARCO', 'Arcos Dorados Holdings Inc.', 8.90),
            ('ARCT', 'Arcturus Therapeutics Holdings Inc.', 23.45), ('ARD', 'Ardmore Shipping Corp.', 12.34),
            ('ARDS', 'Aridis Pharmaceuticals Inc.', 2.34), ('ARDX', 'Ardelyx Inc.', 5.67), ('ARE', 'Alexandria Real Estate Equities Inc.', 134.56),
            ('AREC', 'American Resources Corp.', 1.23), ('AREN', 'Arena Group Holdings Inc.', 2.34),
            ('ARES', 'Ares Management Corp.', 123.45), ('ARGD', 'Argo Group International Holdings Ltd.', 23.45),
            ('ARGO', 'Argo Group International Holdings Ltd.', 23.45), ('ARGU', 'Argus Capital Corp.', 9.90),
            ('ARGX', 'argenx SE', 345.67), ('ARHS', 'Arhaus Inc.', 8.90), ('ARI', 'Apollo Commercial Real Estate Finance Inc.', 12.34),
            ('ARIS', 'Aris Water Solutions Inc.', 12.34), ('ARIZ', 'Arisz Acquisition Corp.', 9.90),
            ('ARKO', 'ARKO Corp.', 8.90), ('ARKR', 'Ark Restaurants Corp.', 23.45), ('ARL', 'American Realty Investors Inc.', 12.34),
            ('ARLO', 'Arlo Technologies Inc.', 8.90), ('ARLP', 'Alliance Resource Partners L.P.', 18.90),
            ('ARM', 'Arm Holdings plc', 89.01), ('ARMK', 'Aramark', 34.56), ('ARMP', 'Armata Pharmaceuticals Inc.', 2.34),
            ('AROC', 'Archrock Inc.', 12.34), ('AROW', 'Arrow Financial Corp.', 34.56), ('ARQ', 'Arq Inc.', 2.34),
            ('ARQQ', 'Arqit Quantum Inc.', 3.45), ('ARQT', 'Arcutis Biotherapeutics Inc.', 12.34),
            ('ARR', 'ARMOUR Residential REIT Inc.', 8.90), ('ARRW', 'Arrowhead Pharmaceuticals Inc.', 23.45),
            ('ARTE', 'Artemis Strategic Investment Corp.', 9.90), ('ARTL', 'Artelo Biosciences Inc.', 1.23),
            ('ARTNA', 'Artesian Resources Corp.', 45.67), ('ARTW', 'Art\'s-Way Manufacturing Co. Inc.', 2.34),
            ('ARW', 'Arrow Electronics Inc.', 123.45), ('ARWR', 'Arrowhead Pharmaceuticals Inc.', 23.45),
            ('AS', 'ams-OSRAM AG', 8.90), ('ASA', 'ASA Gold and Precious Metals Ltd.', 18.90),
            ('ASAI', 'Sendas Distribuidora S.A.', 12.34), ('ASAN', 'Asana Inc.', 12.34), ('ASAX', 'Astrea Acquisition Corp.', 9.90),
            ('ASB', 'Associated Banc-Corp', 23.45), ('ASC', 'Ardmore Shipping Corp.', 12.34), ('ASCB', 'A SPAC II Acquisition Corp.', 9.90),
            ('ASGN', 'ASGN Inc.', 89.01), ('ASH', 'Ashland Inc.', 89.01), ('ASIX', 'AdvanSix Inc.', 34.56),
            ('ASLE', 'AerSale Corp.', 3.45), ('ASLN', 'ASLAN Pharmaceuticals Ltd.', 1.23), ('ASM', 'Avino Silver & Gold Mines Ltd.', 1.23),
            ('ASMB', 'Assembly Biosciences Inc.', 2.34), ('ASML', 'ASML Holding N.V.', 678.90),
            ('ASND', 'Ascendis Pharma A/S', 123.45), ('ASO', 'Academy Sports and Outdoors Inc.', 45.67),
            ('ASPA', 'Abri SPAC I Inc.', 9.90), ('ASPI', 'ASP Isotopes Inc.', 3.45), ('ASPN', 'Aspen Aerogels Inc.', 12.34),
            ('ASPS', 'Altisource Portfolio Solutions S.A.', 8.90), ('ASR', 'Grupo Aeroportuario del Sureste S.A.B. de C.V.', 234.56),
            ('ASRT', 'Assertio Holdings Inc.', 1.23), ('ASRV', 'AmeriServ Financial Inc.', 2.34),
            ('ASST', 'Asset Entities Inc.', 1.23), ('ASTC', 'Astrotech Corp.', 1.23), ('ASTE', 'Astec Industries Inc.', 45.67),
            ('ASTH', 'Astrana Health Inc.', 34.56), ('ASTI', 'Ascent Solar Technologies Inc.', 0.45),
            ('ASTL', 'Algoma Steel Group Inc.', 8.90), ('ASTR', 'Astra Space Inc.', 1.23), ('ASUR', 'Asure Software Inc.', 8.90),
            ('ASX', 'ASE Technology Holding Co. Ltd.', 5.67), ('ASXC', 'Asensus Surgical Inc.', 1.23),
            ('ASYS', 'Amtech Systems Inc.', 8.90), ('AT', 'Atlantic Union Bankshares Corp.', 34.56),
            ('ATAI', 'ATAI Life Sciences N.V.', 2.34), ('ATAK', 'Aurora Technology Acquisition Corp.', 9.90),
            ('ATAQ', 'Altimar Acquisition Corp. II', 9.90), ('ATAR', 'Atara Biotherapeutics Inc.', 3.45),
            ('ATAX', 'America First Multifamily Investors L.P.', 6.78), ('ATC', 'Atotech Ltd.', 23.45),
            ('ATCO', 'Atlas Corp.', 12.34), ('ATCX', 'Atlas Technical Consultants Inc.', 8.90),
            ('ATER', 'Aterian Inc.', 1.23), ('ATEX', 'Anterix Inc.', 45.67), ('ATHA', 'Athira Pharma Inc.', 3.45),
            ('ATHE', 'Alterity Therapeutics Ltd.', 1.23), ('ATHM', 'Autohome Inc.', 23.45), ('ATI', 'ATI Inc.', 45.67),
            ('ATIF', 'ATIF Holdings Ltd.', 1.23), ('ATIP', 'ATI Physical Therapy Inc.', 2.34),
            ('ATKR', 'Atkore Inc.', 123.45), ('ATLC', 'Atlanticus Holdings Corp.', 23.45),
            ('ATLO', 'Ames National Corp.', 23.45), ('ATNF', '180 Life Sciences Corp.', 1.23),
            ('ATNI', 'ATN International Inc.', 34.56), ('ATNM', 'Actinium Pharmaceuticals Inc.', 8.90),
            ('ATOM', 'Atomera Inc.', 8.90), ('ATOS', 'Atossa Therapeutics Inc.', 2.34),
            ('ATR', 'AptarGroup Inc.', 123.45), ('ATRA', 'Atara Biotherapeutics Inc.', 3.45),
            ('ATRC', 'AtriCure Inc.', 34.56), ('ATRI', 'Atrion Corp.', 567.89), ('ATRO', 'Astronics Corp.', 12.34),
            ('ATS', 'ATS Corp.', 34.56), ('ATSG', 'Air Transport Services Group Inc.', 12.34),
            ('ATTO', 'Atento S.A.', 8.90), ('ATUS', 'Altice USA Inc.', 3.45), ('ATVI', 'Activision Blizzard Inc.', 89.01),
            ('ATXG', 'Addentax Group Corp.', 1.23), ('ATXI', 'Avenue Therapeutics Inc.', 1.23),
            ('ATXS', 'Astria Therapeutics Inc.', 8.90), ('AU', 'AngloGold Ashanti Ltd.', 18.90),
            ('AUB', 'Atlantic Union Bankshares Corp.', 34.56), ('AUBN', 'Auburn National Bancorporation Inc.', 34.56),
            ('AUD', 'Audacy Inc.', 1.23), ('AUDC', 'AudioCodes Ltd.', 12.34), ('AUGX', 'Augmedix Inc.', 2.34),
            ('AUID', 'authID Inc.', 1.23), ('AUMN', 'Golden Minerals Co.', 0.89), ('AUPH', 'Aurinia Pharmaceuticals Inc.', 12.34),
            ('AUR', 'Aurora Innovation Inc.', 2.34), ('AURA', 'Aura Biosciences Inc.', 12.34),
            ('AURC', 'Auris Medical Holding Ltd.', 1.23), ('AUROW', 'Aurora Innovation Inc.', 0.45),
            ('AUTL', 'Autolus Therapeutics plc', 3.45)
        ]
    for symbol, name, price in stocks:
        stock = Stock(symbol=symbol, name=name, price=price)
        db.session.add(stock)
    db.session.commit()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists!', 'danger')
            return redirect(url_for('register'))
        
        user = User(username=username, email=email, password=generate_password_hash(password))
        db.session.add(user)
        db.session.commit()
        
        login_user(user)
        flash('Registration successful!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password, password):
            login_user(user)
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials!', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out!', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    page = request.args.get('page', 1, type=int)
    stocks = Stock.query.paginate(page=page, per_page=20, error_out=False)
    
    # Update prices
    for stock in stocks.items:
        stock.price = round(stock.price * (1 + random.uniform(-0.05, 0.05)), 2)
    db.session.commit()
    
    portfolio_items = db.session.query(Portfolio, Stock).join(Stock).filter(Portfolio.user_id == current_user.id).all()
    portfolio_value = sum(item.quantity * stock.price for item, stock in portfolio_items)
    portfolio_map = {stock.id: item.quantity for item, stock in portfolio_items}
    
    return render_template('dashboard.html', stocks=stocks, portfolio_value=portfolio_value, portfolio_map=portfolio_map)

@app.route('/buy', methods=['POST'])
@login_required
def buy_stock():
    stock_id = int(request.form['stock_id'])
    quantity = int(request.form['quantity'])
    
    stock = Stock.query.get(stock_id)
    total_cost = stock.price * quantity
    
    if current_user.wallet_balance < total_cost:
        flash(f'Insufficient funds! Need ${total_cost:.2f}', 'danger')
        return redirect(url_for('dashboard'))
    
    current_user.wallet_balance -= total_cost
    
    portfolio_item = Portfolio.query.filter_by(user_id=current_user.id, stock_id=stock_id).first()
    if portfolio_item:
        portfolio_item.quantity += quantity
    else:
        portfolio_item = Portfolio(user_id=current_user.id, stock_id=stock_id, quantity=quantity)
        db.session.add(portfolio_item)
    
    transaction = Transaction(user_id=current_user.id, stock_id=stock_id, quantity=quantity, price=stock.price, type='buy')
    db.session.add(transaction)
    db.session.commit()
    
    flash(f'Bought {quantity} shares of {stock.symbol} for ${total_cost:.2f}!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/sell', methods=['POST'])
@login_required
def sell_stock():
    stock_id = int(request.form['stock_id'])
    quantity = int(request.form['quantity'])
    
    stock = Stock.query.get(stock_id)
    portfolio_item = Portfolio.query.filter_by(user_id=current_user.id, stock_id=stock_id).first()
    
    if not portfolio_item or portfolio_item.quantity < quantity:
        flash('Not enough shares!', 'danger')
        return redirect(url_for('dashboard'))
    
    total_gain = stock.price * quantity
    current_user.wallet_balance += total_gain
    
    if portfolio_item.quantity == quantity:
        db.session.delete(portfolio_item)
    else:
        portfolio_item.quantity -= quantity
    
    transaction = Transaction(user_id=current_user.id, stock_id=stock_id, quantity=quantity, price=stock.price, type='sell')
    db.session.add(transaction)
    db.session.commit()
    
    flash(f'Sold {quantity} shares of {stock.symbol} for ${total_gain:.2f}!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/portfolio')
@login_required
def portfolio():
    portfolio_items = db.session.query(Portfolio, Stock).join(Stock).filter(Portfolio.user_id == current_user.id).all()
    total_value = sum(item.quantity * stock.price for item, stock in portfolio_items)
    return render_template('portfolio.html', portfolio_items=portfolio_items, total_value=total_value)

@app.route('/transactions')
@login_required
def transactions():
    transactions = db.session.query(Transaction, Stock).join(Stock).filter(Transaction.user_id == current_user.id).order_by(Transaction.timestamp.desc()).all()
    return render_template('transactions.html', transactions=transactions)

@app.route('/education')
def education():
    return render_template('education.html')

if __name__ == '__main__':
    print('Stock Market Simulator Starting...')
    print('Visit: http://127.0.0.1:5000')
    app.run(debug=True, host='127.0.0.1', port=5000)