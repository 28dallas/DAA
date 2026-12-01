# Dreams Alive Africa website (frontend)
Static HTML/CSS/JS, no build step. Open index.html or deploy the folder to Vercel/Netlify/cPanel.

## Add your photos (assets/img/)
logo.png (navbar logo, replaces text mark), favicon.png, hero.jpg (square-ish, shown in circle), youth.jpg, team.jpg,
mental-health.jpg, climate.jpg, agri-nutrition.jpg, education.jpg. Missing images fall back to colour gradients.

## Backend hookup
assets/js/main.js: set API_BASE. Forms POST multipart FormData to:
/api/membership/ (full_name, phone, email, address, proposer, seconder, payment_proof file, agree)
/api/partnership/ (organisation, contact, email, message)  /api/contact/ (name, email, subject, message)

## To fill in
Paybill/Till and bank details (get-involved.html, "to be added"), phone number if desired.
