# -*- coding: utf-8 -*-
from flask import Blueprint, jsonify, request
from app import db
from functools import wraps


def api_response(data=None, message='success', code=200):
    """统一API响应格式"""
    response = {
        'code': code,
        'message': message,
        'data': data
    }
    return jsonify(response), code


def handle_errors(f):
    """错误处理装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except Exception as e:
            db.session.rollback()
            return api_response(None, str(e), 500)
    return decorated_function
