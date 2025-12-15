

db = db.getSiblingDB('infracciones_db');


db.vehicles.createIndex({ "plate": 1 }, { unique: true });


db.vehicles.insertOne({
    plate: "SIN123",
    model: "Sandero",
    brand: "Renault",
    color: "Rojo",
    owner_id: "1001001000",
    infractions: [],
    created_at: new Date()
});


db.vehicles.insertOne({
    plate: "CON456",
    model: "Spark GT",
    brand: "Chevrolet",
    color: "Blanco",
    owner_id: "2002002000",
    infractions: [
        {
            code: "C35",
            date: new Date(new Date().setFullYear(new Date().getFullYear() - 1)),
            city: "Bogotá D.C.",
            details: "No realizar la revisión técnico-mecánica en el plazo legal.",
            status: "Pendiente de pago",
            amount: 580000.00
        },
        {
            code: "D04",
            date: new Date(), 
            city: "Medellín",
            details: "Conducir sin portar el SOAT o que este no se encuentre vigente.",
            status: "Notificada",
            amount: 1160000.00
        }
    ],
    created_at: new Date()
});

print("Datos de prueba cargados exitosamente en la base de datos 'infracciones_db'.");