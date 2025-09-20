// MongoDB initialization script
db = db.getSiblingDB('cattle_classifier');

// Create collections
db.createCollection('images');
db.createCollection('metrics');
db.createCollection('breeds');

// Create indexes for better performance
db.images.createIndex({ "timestamp": 1 });
db.images.createIndex({ "predicted_breed": 1 });
db.images.createIndex({ "corrected_breed": 1 });
db.images.createIndex({ "is_reviewed": 1 });
db.images.createIndex({ "image_path": 1 });

db.metrics.createIndex({ "timestamp": 1 });
db.metrics.createIndex({ "metric_type": 1 });

db.breeds.createIndex({ "name": 1 });

// Insert initial breed data
db.breeds.insertMany([
  {
    name: "Gir Cow",
    type: "cow",
    origin: "Gujarat, India",
    milk_yield: "3000-4000 liters/year",
    traits: ["High milk production", "Heat tolerant", "Disease resistant"],
    color: "Red to brown with white spots",
    description: "One of the most popular dairy cattle breeds in India, known for high milk production and adaptability to tropical climates."
  },
  {
    name: "Sahiwal Cow",
    type: "cow",
    origin: "Punjab, Pakistan/India",
    milk_yield: "2500-3500 liters/year",
    traits: ["Excellent milk quality", "Heat tolerant", "Good temperament"],
    color: "Red to brown",
    description: "Famous for its high milk yield and excellent milk quality, well-suited for hot and dry climates."
  },
  {
    name: "Murrah Buffalo",
    type: "buffalo",
    origin: "Haryana, India",
    milk_yield: "2000-3000 liters/year",
    traits: ["High fat content milk", "Strong build", "Good for draught"],
    color: "Black",
    description: "Premium buffalo breed known for high-fat content milk and strong physical constitution."
  }
]);

print('Database initialized successfully');


