// Global variables to store environmental data and art parameters
let environmentalData = {
    temperature: 20,
    humidity: 50,
    pm2_5: 10,
    wind_speed: 5,
    weather_description: "clear sky",
    timestamp: new Date().toISOString()
};

// Target art parameters from the backend, will be smoothly interpolated to
let targetArtParams = {
    hue: 120, // Green
    lineThickness: 2,
    lineOpacity: 80,
    chaosFactor: 0.1,
    saturation: 80,
    brightness: 80
};

// Current art parameters, which animate towards targetArtParams
let currentArtParams = { ...targetArtParams };

// Interpolation speed for smooth transitions
const lerpSpeed = 0.03; // Adjust for faster/slower animation

// Art generation specific variables
let lastX, lastY; // For drawing lines

function setup() {
    // Create the canvas, adjusting size for responsiveness
    createCanvas(min(windowWidth * 0.9, 800), min(windowHeight * 0.7, 600));
    colorMode(HSB, 360, 100, 100, 100); // Set color mode to HSB (Hue, Saturation, Brightness, Alpha)
    background(0); // Initial black background

    // Initialize drawing position
    lastX = width / 2;
    lastY = height / 2;

    // Fetch initial data immediately
    fetchNewData();
    // Set an interval to fetch new data periodically (e.g., every 30 seconds)
    setInterval(fetchNewData, 30000); // 30 seconds
}

function draw() {
    // Smoothly interpolate current art parameters towards target parameters
    for (const key in targetArtParams) {
        currentArtParams[key] = lerp(currentArtParams[key], targetArtParams[key], lerpSpeed);
    }

    // Apply a semi-transparent background to create a subtle trail/fade effect
    background(0, 0, 0, 5); // Black with 5% opacity for trailing effect

    // Set drawing style based on current art parameters
    noFill(); // Don't fill shapes
    strokeWeight(currentArtParams.lineThickness);
    stroke(currentArtParams.hue, currentArtParams.saturation, currentArtParams.brightness, currentArtParams.lineOpacity);

    // --- Generative Art Logic (Dynamic Lines with Perlin Noise) ---
    // Use Perlin noise to create organic, flowing movement
    // The 'chaosFactor' from environmental data directly influences the randomness/jaggedness
    
    // Increment the noise seed based on frameCount and chaosFactor for dynamic movement
    let noiseX = noise(frameCount * 0.005 * currentArtParams.chaosFactor, 100);
    let noiseY = noise(frameCount * 0.005 * currentArtParams.chaosFactor, 200);

    // Map noise values to coordinates within a certain range
    let newX = map(noiseX, 0, 1, width * 0.1, width * 0.9);
    let newY = map(noiseY, 0, 1, height * 0.1, height * 0.9);

    // Draw a line segment from the last point to the new point
    line(lastX, lastY, newX, newY);

    // Update lastX and lastY for the next frame
    lastX = newX;
    lastY = newY;

    // Optional: Reset drawing if it goes too far off-screen or for a new pattern
    // This prevents the lines from eventually leaving the canvas completely
    if (dist(lastX, lastY, width/2, height/2) > max(width, height) * 0.45) {
        lastX = width / 2;
        lastY = height / 2;
    }
}

// Function to handle window resizing for responsiveness
function windowResized() {
    resizeCanvas(min(windowWidth * 0.9, 800), min(windowHeight * 0.7, 600));
    background(0); // Clear canvas on resize
}

// Function to fetch data from Flask backend
async function fetchNewData() {
    const location = document.getElementById('locationInput').value;
    const dataDisplay = document.getElementById('dataDisplay');
    dataDisplay.innerHTML = `<p>Fetching data for ${location}...</p>`;

    try {
        const response = await fetch('/get_art_parameters', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ location: location })
        });
        const data = await response.json();

        if (response.ok) {
            environmentalData = data.environmental_data;
            targetArtParams = data.art_parameters;
            
            // Update data display
            dataDisplay.innerHTML = `
                <p><strong>Last Updated:</strong> ${new Date(environmentalData.timestamp).toLocaleTimeString()}</p>
                <p><strong>Location:</strong> ${location}</p>
                <p><strong>Temperature:</strong> ${environmentalData.temperature}°C</p>
                <p><strong>Humidity:</strong> ${environmentalData.humidity}%</p>
                <p><strong>PM2.5:</strong> ${environmentalData.pm2_5} µg/m³</p>
                <p><strong>Wind Speed:</strong> ${environmentalData.wind_speed} m/s</p>
                <p><strong>Weather:</strong> ${environmentalData.weather_description}</p>
            `;
        } else {
            dataDisplay.innerHTML = `<p style="color: red;">Error: ${data.error}</p>`;
        }
    } catch (error) {
        console.error("Error fetching data:", error);
        dataDisplay.innerHTML = `<p style="color: red;">Network Error: Could not connect to backend.</p>`;
    }
}

// Helper for linear interpolation
function lerp(start, end, amt) {
    return (1 - amt) * start + amt * end;
}