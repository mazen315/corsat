from flask import Flask
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_ckeditor import CKEditor
from flask_modals import Modal
app = Flask(__name__)
app.config['SECRET_KEY'] = '1ad322ab936ef7c24497cb8286436892663d058b1983b5e5819d6cc1c75e2a60'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
ckeditor = CKEditor(app)
modal = Modal(app)
login_manager.login_message_category = 'info'
from corsat import routes