from app import create_app

app = create_app()

if __name__ == '__main__':
    from seed import seed_if_empty
    with app.app_context():
        if seed_if_empty():
            print('Sample data was added (the database had no courses).')
    app.run(debug=True)
