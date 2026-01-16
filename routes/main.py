"""
Main Navigation Routes
WHY: Serves HTML pages for the user interface
"""

from flask import Blueprint, render_template

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    """
    Landing page with navigation options
    WHY: Central hub for accessing all portal features
    """
    return render_template('index.html')


@main_bp.route('/checklist')
def checklist():
    """
    ESD Checklist page - frequency and item selection
    WHY: First step in data entry workflow
    """
    return render_template('checklist.html')


@main_bp.route('/ionizer/entry')
def ionizer_entry():
    """
    Ionizer data entry form
    WHY: Primary data collection interface
    """
    return render_template('ionizer_entry.html')


@main_bp.route('/reports')
def reports():
    """
    Report selection and display page
    WHY: Unified interface for all reporting needs
    """
    return render_template('reports.html')