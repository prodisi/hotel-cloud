from flask import Blueprint, render_template, request, redirect, url_for, flash
from .models import db, Room, RoomType, Guest, Booking, User
from datetime import datetime
from flask_login import login_user, logout_user, login_required, current_user

main_bp = Blueprint('main', __name__)

# 1. HALAMAN PUBLIK (Untuk Pelanggan - Tanpa Login)
@main_bp.route('/')
def index():
    room_types = RoomType.query.all()
    available_count = Room.query.filter_by(status='available').count()
    return render_template('public_index.html', 
                           room_types=room_types, 
                           available_count=available_count)

# 2. HALAMAN DASHBOARD (Untuk Staf - Harus Login)
# Ubah nama fungsi ini menjadi 'dashboard', bukan 'index'
@main_bp.route('/dashboard')
@login_required
def dashboard():
    available_count = Room.query.filter_by(status='available').count()
    total_rooms = Room.query.count()
    available_rooms = Room.query.filter_by(status='available').all()
    
    occupancy_rate = 0
    if total_rooms > 0:
        occupancy_rate = ((total_rooms - available_count) / total_rooms) * 100

    return render_template('dashboard.html', 
                           available_count=available_count, 
                           total_rooms=total_rooms,
                           available_rooms=available_rooms,
                           occupancy_rate=occupancy_rate)

# 3. LOGIN & LOGOUT
@main_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and user.password == password:
            login_user(user)
            return redirect(url_for('main.dashboard')) # Arahkan ke dashboard
        flash('Login Gagal!')
    return render_template('login.html')

@main_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('main.index'))

# 4. MANAJEMEN KAMAR (Harus Login)
@main_bp.route('/rooms')
@login_required
def list_rooms():
    rooms = Room.query.all()
    room_types = RoomType.query.all()
    return render_template('rooms.html', rooms=rooms, room_types=room_types)

@main_bp.route('/add_room', methods=['POST'])
@login_required
def add_room():
    room_number = request.form.get('room_number')
    room_type_id = request.form.get('room_type_id')
    new_room = Room(room_number=room_number, room_type_id=room_type_id, status='available')
    db.session.add(new_room)
    db.session.commit()
    return redirect(url_for('main.list_rooms'))

# 5. MANAJEMEN RESERVASI (Harus Login)
@main_bp.route('/bookings')
@login_required
def list_bookings():
    bookings = Booking.query.order_by(Booking.created_at.desc()).all()
    rooms = Room.query.filter_by(status='available').all()
    return render_template('bookings.html', bookings=bookings, rooms=rooms)

@main_bp.route('/add_booking', methods=['POST'])
@login_required
def add_booking():
    guest_name = request.form.get('guest_name')
    room_id = request.form.get('room_id')
    check_in = datetime.strptime(request.form.get('check_in'), '%Y-%m-%d').date()
    check_out = datetime.strptime(request.form.get('check_out'), '%Y-%m-%d').date()
    
    room = Room.query.get(room_id)
    duration = (check_out - check_in).days or 1
    total_price = room.room_type.price_per_night * duration

    new_guest = Guest(full_name=guest_name)
    db.session.add(new_guest)
    db.session.flush()

    new_booking = Booking(guest_id=new_guest.id, room_id=room_id, check_in_date=check_in, 
                          check_out_date=check_out, total_price=total_price, status='confirmed')
    room.status = 'occupied'
    db.session.add(new_booking)
    db.session.commit()
    return redirect(url_for('main.list_bookings'))

@main_bp.route('/checkout/<int:booking_id>')
@login_required
def checkout(booking_id):
    booking = Booking.query.get(booking_id)
    room = Room.query.get(booking.room_id)
    room.status = 'available'
    booking.status = 'checked_out'
    db.session.commit()
    return redirect(url_for('main.list_bookings'))