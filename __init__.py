"""
Pages module initialization
"""
from .text_analysis import text_analysis_page
from .image_analysis import image_analysis_page
from .dashboard import dashboard_page
from .about import about_page

__all__ = [
    'text_analysis_page',
    'image_analysis_page',
    'dashboard_page',
    'about_page'
]