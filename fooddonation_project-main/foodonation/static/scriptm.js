// Create map centered at Navi Mumbai
var map = L.map('map').setView([19.0330, 73.0297], 11);

// Load map tiles
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: 'OpenStreetMap'
}).addTo(map);

// Fetch location data from Flask backend
fetch('/admin/map-data')
.then(response => response.json())
.then(data => {

    data.locations.forEach(function(loc) {

        L.marker([loc.lat, loc.lng])
            .addTo(map)
            .bindPopup("Food: " + loc.food);

    });

})
.catch(error => {
    console.log("Error loading map data:", error);
});
