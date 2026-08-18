import os

import psycopg
import requests
from dotenv import load_dotenv
from flask import Flask, abort, flash, redirect, render_template, request, url_for

from page_analyzer.db import close_connection
from page_analyzer.repository import UrlCheckRepository, UrlRepository
from page_analyzer.url_checker import check_url
from page_analyzer.url_validator import normalize_url, validate_url

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')

app.teardown_appcontext(close_connection)

repo = UrlRepository()
check_repo = UrlCheckRepository()


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/urls', methods=['GET'])
def urls_index():
    urls = repo.get_all()
    last_checks = check_repo.get_last_checks()
    return render_template('urls/index.html', urls=urls, last_checks=last_checks)


@app.route('/urls', methods=['POST'])
def urls_create():
    url = request.form.get('url', '').strip()
    errors = validate_url(url)
    if errors:
        return render_template('index.html', url=url, errors=errors), 422

    name = normalize_url(url)
    existing_url = repo.find_by_name(name)
    if existing_url:
        flash('Страница уже существует', 'info')
        return redirect(url_for('urls_show', id=existing_url['id']))

    new_id = repo.save(name)
    flash('Страница успешно добавлена', 'success')
    return redirect(url_for('urls_show', id=new_id))


@app.route('/urls/<int:id>')
def urls_show(id):
    url = repo.find_by_id(id)
    if url is None:
        abort(404)
    checks = check_repo.find_by_url_id(id)
    return render_template('urls/show.html', url=url, checks=checks)


@app.route('/urls/<int:id>/checks', methods=['POST'])
def url_checks_create(id):
    url = repo.find_by_id(id)
    if url is None:
        abort(404)

    try:
        check_data = check_url(url['name'])
    except requests.RequestException:
        flash('Произошла ошибка при проверке', 'danger')
        return redirect(url_for('urls_show', id=id))

    try:
        check_repo.save(id, check_data)
        flash('Страница успешно проверена', 'success')
    except psycopg.Error:
        flash('Произошла ошибка при проверке', 'danger')

    return redirect(url_for('urls_show', id=id))
