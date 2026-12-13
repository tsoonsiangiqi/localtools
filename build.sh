#!/bin/sh
set -e
cd "$(dirname "$0")"
for s in build_specs build_pages build_convert build_pdftools build_calcs build_objects build_imagetools build_home build_about build_extras build_i18n build_landing build_exam build_country finalize seo_boost; do python3 scripts/$s.py; done
