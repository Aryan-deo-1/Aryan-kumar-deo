from flask import Flask, request, render_template, redirect, url_for
import os

app = Flask(__name__)

# Folder to store uploaded images
UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Create uploads folder if not exists
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# In-Memory Database
lost_items = []
found_items = []
item_id_counter = 0


@app.route('/')
def index():
    active_lost = [item for item in lost_items if not item['resolved']]
    active_found = [item for item in found_items if not item['resolved']]
    return render_template('index.html', lost=active_lost, found=active_found)


@app.route('/add', methods=['POST'])
def add_item():
    global item_id_counter
    item_id_counter += 1

    # Image upload only for "found" items
    image_filename = None
    if request.form['status'] == "found" and 'image' in request.files:
        image_file = request.files['image']
        if image_file.filename != "":
            image_filename = f"{item_id_counter}_{image_file.filename}"
            image_file.save(os.path.join(app.config['UPLOAD_FOLDER'], image_filename))

    new_item = {
        'id': item_id_counter,
        'status': request.form['status'],
        'item_name': request.form['item_name'],
        'color': request.form['color'],
        'location': request.form['location'],
        'description': request.form['description'],
        'phone_number': request.form['phone_number'],
        'image': image_filename,
        'resolved': False
    }

    if new_item['status'] == 'lost':
        lost_items.append(new_item)
    else:
        found_items.append(new_item)

    return redirect(url_for('index'))


@app.route('/resolve/<int:item_id>')
def resolve_item(item_id):
    for item in lost_items:
        if item['id'] == item_id:
            item['resolved'] = True
            break

    for item in found_items:
        if item['id'] == item_id:
            item['resolved'] = True
            break

    return redirect(url_for('index'))


@app.route('/matches/<int:lost_item_id>')
def find_matches(lost_item_id):
    lost_item = None
    for item in lost_items:
        if item['id'] == lost_item_id:
            lost_item = item
            break

    if lost_item is None:
        return redirect(url_for('index'))

    matches = []
    for found_item in found_items:
        if found_item['resolved']:
            continue

        if (lost_item['item_name'].lower() in found_item['item_name'].lower() and
            lost_item['color'].lower() in found_item['color'].lower()):
            matches.append(found_item)

    return render_template('matches.html', lost_item=lost_item, matches=matches)


if __name__ == '__main__':
    app.run(debug=True)
