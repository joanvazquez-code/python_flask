from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from models.contacts import Contact
from app.extensions import db

contacts_bp = Blueprint('contacts', __name__, url_prefix='/contacts')


@contacts_bp.route('/')
@login_required
def dashboard():
    search = request.args.get('search', '').strip()
    view = request.args.get('view', 'kanban')  # kanban or list

    query = Contact.query.filter_by(user_id=current_user.id)

    if search:
        like = f'%{search}%'
        query = query.filter(
            db.or_(
                Contact.name.ilike(like),
                Contact.email.ilike(like),
                Contact.company.ilike(like),
                Contact.phone.ilike(like),
            )
        )

    contacts = query.order_by(Contact.name.asc()).all()
    return render_template('contacts/dashboard.html',
                           contacts=contacts,
                           search=search,
                           view=view)


@contacts_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    if request.method == 'POST':
        contact = Contact(
            name=request.form.get('name', '').strip(),
            email=request.form.get('email', '').strip(),
            phone=request.form.get('phone', '').strip(),
            mobile=request.form.get('mobile', '').strip(),
            company=request.form.get('company', '').strip(),
            job_title=request.form.get('job_title', '').strip(),
            street=request.form.get('street', '').strip(),
            city=request.form.get('city', '').strip(),
            state=request.form.get('state', '').strip(),
            zip_code=request.form.get('zip_code', '').strip(),
            country=request.form.get('country', '').strip(),
            website=request.form.get('website', '').strip(),
            notes=request.form.get('notes', '').strip(),
            contact_type=request.form.get('contact_type', 'person'),
            user_id=current_user.id
        )

        if not contact.name:
            flash('El nombre es obligatorio.', 'error')
            return render_template('contacts/form.html', contact=contact, editing=False)

        db.session.add(contact)
        db.session.commit()
        flash('Contacto creado correctamente.', 'success')
        return redirect(url_for('contacts.detail', contact_id=contact.id))

    return render_template('contacts/form.html', contact=None, editing=False)


@contacts_bp.route('/<int:contact_id>')
@login_required
def detail(contact_id):
    contact = Contact.query.get_or_404(contact_id)
    if contact.user_id != current_user.id:
        flash('No tienes permiso para ver este contacto.', 'error')
        return redirect(url_for('contacts.dashboard'))
    return render_template('contacts/detail.html', contact=contact)


@contacts_bp.route('/<int:contact_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(contact_id):
    contact = Contact.query.get_or_404(contact_id)
    if contact.user_id != current_user.id:
        flash('No tienes permiso para editar este contacto.', 'error')
        return redirect(url_for('contacts.dashboard'))

    if request.method == 'POST':
        contact.name = request.form.get('name', '').strip()
        contact.email = request.form.get('email', '').strip()
        contact.phone = request.form.get('phone', '').strip()
        contact.mobile = request.form.get('mobile', '').strip()
        contact.company = request.form.get('company', '').strip()
        contact.job_title = request.form.get('job_title', '').strip()
        contact.street = request.form.get('street', '').strip()
        contact.city = request.form.get('city', '').strip()
        contact.state = request.form.get('state', '').strip()
        contact.zip_code = request.form.get('zip_code', '').strip()
        contact.country = request.form.get('country', '').strip()
        contact.website = request.form.get('website', '').strip()
        contact.notes = request.form.get('notes', '').strip()
        contact.contact_type = request.form.get('contact_type', 'person')

        if not contact.name:
            flash('El nombre es obligatorio.', 'error')
            return render_template('contacts/form.html', contact=contact, editing=True)

        db.session.commit()
        flash('Contacto actualizado correctamente.', 'success')
        return redirect(url_for('contacts.detail', contact_id=contact.id))

    return render_template('contacts/form.html', contact=contact, editing=True)


@contacts_bp.route('/<int:contact_id>/delete', methods=['POST'])
@login_required
def delete(contact_id):
    contact = Contact.query.get_or_404(contact_id)
    if contact.user_id != current_user.id:
        flash('No tienes permiso para eliminar este contacto.', 'error')
        return redirect(url_for('contacts.dashboard'))

    db.session.delete(contact)
    db.session.commit()
    flash('Contacto eliminado correctamente.', 'success')
    return redirect(url_for('contacts.dashboard'))
