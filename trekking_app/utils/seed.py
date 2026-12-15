from datetime import date

def seed_data():
    from models.models import User, Trek
    from app import db, bcrypt

    if User.query.filter_by(email='admin@trek.com').first():
        return  # Already seeded

    # Create admin
    admin = User(
        name='Admin User',
        email='admin@trek.com',
        password=bcrypt.generate_password_hash('admin123').decode('utf-8'),
        role='admin',
        phone='9999999999'
    )
    # Create staff
    staff1 = User(
        name='Ravi Sharma',
        email='staff@trek.com',
        password=bcrypt.generate_password_hash('staff123').decode('utf-8'),
        role='staff',
        phone='8888888888'
    )
    # Create demo user
    user1 = User(
        name='Arjun Patel',
        email='user@trek.com',
        password=bcrypt.generate_password_hash('user123').decode('utf-8'),
        role='user',
        phone='7777777777'
    )
    db.session.add_all([admin, staff1, user1])
    db.session.commit()

    treks = [
        Trek(name='Himalayan Base Camp', location='Uttarakhand', difficulty='Hard',
             description='A challenging trek to the base of the mighty Himalayas through dense forests and high altitude passes.',
             duration_days=7, price=8500, total_slots=20, available_slots=20,
             start_date=date(2026, 9, 1), end_date=date(2026, 9, 7), status='Open',
             assigned_staff_id=staff1.id, image_url='https://images.unsplash.com/photo-1486325212027-8081e485255e?w=600'),
        Trek(name='Valley of Flowers', location='Himachal Pradesh', difficulty='Moderate',
             description='A scenic trek through vibrant meadows and alpine flowers in the heart of the Himalayas.',
             duration_days=5, price=5000, total_slots=15, available_slots=15,
             start_date=date(2026, 8, 15), end_date=date(2026, 8, 19), status='Open',
             assigned_staff_id=staff1.id, image_url='https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?w=600'),
        Trek(name='Kedarkantha Peak', location='Uttarakhand', difficulty='Easy',
             description='Perfect for beginners, this winter trek offers stunning panoramic Himalayan views.',
             duration_days=4, price=3500, total_slots=25, available_slots=25,
             start_date=date(2026, 12, 10), end_date=date(2026, 12, 13), status='Open',
             assigned_staff_id=staff1.id, image_url='https://images.unsplash.com/photo-1551632811-561732d1e306?w=600'),
        Trek(name='Roopkund Mystery Lake', location='Uttarakhand', difficulty='Hard',
             description='Trek to the mystical skeleton lake hidden among the Himalayan peaks.',
             duration_days=8, price=9000, total_slots=12, available_slots=0,
             start_date=date(2026, 9, 20), end_date=date(2026, 9, 27), status='Closed',
             assigned_staff_id=staff1.id, image_url='https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=600'),
        Trek(name='Hampta Pass Crossing', location='Himachal Pradesh', difficulty='Moderate',
             description='A dramatic pass connecting the lush Kullu valley with the barren Lahaul valley.',
             duration_days=5, price=6000, total_slots=18, available_slots=18,
             start_date=date(2026, 10, 5), end_date=date(2026, 10, 9), status='Open',
             assigned_staff_id=staff1.id, image_url='https://images.unsplash.com/photo-1682687220063-4742bd7fd538?w=600'),
    ]
    db.session.add_all(treks)
    db.session.commit()
