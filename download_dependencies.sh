#!/bin/bash
mkdir -p static/vendor/{leaflet/images,chartjs,feather-icons,marked,dompurify}

echo "Téléchargement de Leaflet..."
wget -q https://unpkg.com/leaflet@1.9.4/dist/leaflet.css -O static/vendor/leaflet/leaflet.css
wget -q https://unpkg.com/leaflet@1.9.4/dist/leaflet.js -O static/vendor/leaflet/leaflet.js
wget -q https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png -O static/vendor/leaflet/images/marker-icon.png
wget -q https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png -O static/vendor/leaflet/images/marker-icon-2x.png
wget -q https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png -O static/vendor/leaflet/images/marker-shadow.png
wget -q https://unpkg.com/leaflet@1.9.4/dist/images/layers.png -O static/vendor/leaflet/images/layers.png
wget -q https://unpkg.com/leaflet@1.9.4/dist/images/layers-2x.png -O static/vendor/leaflet/images/layers-2x.png

echo "Téléchargement de Chart.js..."
wget -q https://cdn.jsdelivr.net/npm/chart.js/dist/chart.umd.js -O static/vendor/chartjs/chart.umd.js

echo "Téléchargement de Feather Icons..."
wget -q https://cdn.jsdelivr.net/npm/feather-icons/dist/feather.min.js -O static/vendor/feather-icons/feather.min.js

echo "Téléchargement des dépendances optionnelles..."
wget -q https://cdn.jsdelivr.net/npm/marked/lib/marked.esm.js -O static/vendor/marked/marked.esm.js
wget -q https://cdn.jsdelivr.net/npm/dompurify/dist/purify.es.min.js -O static/vendor/dompurify/purify.es.min.js

echo "Téléchargement terminé !"
