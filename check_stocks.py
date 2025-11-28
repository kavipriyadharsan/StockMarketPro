from app import app, Stock

with app.app_context():
    count = Stock.query.count()
    print(f'Current stocks in database: {count}')
    
    if count > 0:
        print('First 10 stocks:')
        for stock in Stock.query.limit(10).all():
            print(f'{stock.symbol}: {stock.name}')