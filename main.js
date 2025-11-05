const API_BASE_URL = 'http://localhost:5000/api';

// DOM Content Loaded
document.addEventListener('DOMContentLoaded', function() {
    loadInventory();
    loadAllDonors();
    setupEventListeners();
});

function setupEventListeners() {
    // Donor form submission
    document.getElementById('donorForm').addEventListener('submit', function(e) {
        e.preventDefault();
        registerDonor();
    });

    // Request form submission
    document.getElementById('requestForm').addEventListener('submit', function(e) {
        e.preventDefault();
        createBloodRequest();
    });
}

// Navigation
function showSection(sectionId) {
    // Hide all sections
    document.querySelectorAll('.section').forEach(section => {
        section.classList.add('hidden');
    });
    
    // Show selected section
    document.getElementById(sectionId).classList.remove('hidden');
    
    // Update navigation
    document.querySelectorAll('.nav-link').forEach(link => {
        link.classList.remove('active');
    });
    document.querySelector(`[href="#${sectionId}"]`).classList.add('active');
    
    // Scroll to top
    window.scrollTo(0, 0);
}

// Loading functions
function showLoading() {
    document.getElementById('loading').classList.remove('hidden');
}

function hideLoading() {
    document.getElementById('loading').classList.add('hidden');
}

// API Functions
async function registerDonor() {
    const formData = new FormData(document.getElementById('donorForm'));
    const donorData = Object.fromEntries(formData);
    
    try {
        showLoading();
        const response = await fetch(`${API_BASE_URL}/donors/register`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(donorData)
        });

        const result = await response.json();

        if (response.ok) {
            alert('Donor registered successfully!');
            document.getElementById('donorForm').reset();
            loadAllDonors(); // Refresh donors list
        } else {
            alert('Error: ' + result.error);
        }
    } catch (error) {
        alert('Network error: ' + error.message);
    } finally {
        hideLoading();
    }
}

async function createBloodRequest() {
    const formData = new FormData(document.getElementById('requestForm'));
    const requestData = Object.fromEntries(formData);
    requestData.units_required = parseInt(requestData.units_required);
    
    try {
        showLoading();
        const response = await fetch(`${API_BASE_URL}/requests/create`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(requestData)
        });

        const result = await response.json();

        if (response.ok) {
            alert('Blood request submitted successfully!');
            document.getElementById('requestForm').reset();
        } else {
            alert('Error: ' + result.error);
        }
    } catch (error) {
        alert('Network error: ' + error.message);
    } finally {
        hideLoading();
    }
}

async function findDonors() {
    const bloodGroup = document.getElementById('requestBloodGroup').value;
    const location = document.getElementById('requestLocation').value;
    
    if (!bloodGroup) {
        alert('Please select a blood group first');
        return;
    }
    
    try {
        showLoading();
        const response = await fetch(`${API_BASE_URL}/donors/search`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                blood_group: bloodGroup,
                location: location,
                max_donors: 10
            })
        });

        const result = await response.json();

        if (response.ok) {
            displayMatchingDonors(result.donors);
        } else {
            alert('Error: ' + result.error);
        }
    } catch (error) {
        alert('Network error: ' + error.message);
    } finally {
        hideLoading();
    }
}

function displayMatchingDonors(donors) {
    const donorsList = document.getElementById('donorsList');
    const resultsSection = document.getElementById('matchingResults');
    
    if (donors.length === 0) {
        donorsList.innerHTML = '<p>No matching donors found. Please try different criteria.</p>';
    } else {
        donorsList.innerHTML = donors.map(donor => `
            <div class="donor-card">
                <h4>${donor.name}</h4>
                <div class="donor-info">
                    <strong>Blood Group:</strong> ${donor.blood_group}<br>
                    <strong>Location:</strong> ${donor.location}<br>
                    <strong>Age:</strong> ${donor.age} years<br>
                    <strong>Phone:</strong> ${donor.phone}<br>
                    <strong>Health Status:</strong> ${donor.health_status}<br>
                    <strong>Last Donation:</strong> ${donor.last_donation_date || 'Never'}
                </div>
                <div class="match-score ${getScoreClass(donor.match_score)}">
                    Match Score: ${donor.match_score}% (${donor.compatibility})
                </div>
            </div>
        `).join('');
    }
    
    resultsSection.classList.remove('hidden');
}

function getScoreClass(score) {
    if (score >= 70) return 'score-high';
    if (score >= 50) return 'score-medium';
    return 'score-low';
}

async function loadInventory() {
    try {
        const response = await fetch(`${API_BASE_URL}/blood/inventory`);
        const result = await response.json();

        if (response.ok) {
            displayInventory(result.inventory);
        } else {
            console.error('Error loading inventory:', result.error);
        }
    } catch (error) {
        console.error('Network error:', error);
    }
}

function displayInventory(inventory) {
    const inventoryGrid = document.getElementById('inventoryGrid');
    
    inventoryGrid.innerHTML = inventory.map(item => `
        <div class="blood-group-card">
            <div class="blood-group">${item.blood_group}</div>
            <div class="units-available">${item.units_available} Units</div>
            <div class="status ${item.units_available > 5 ? 'status-adequate' : 'status-low'}">
                ${item.units_available > 5 ? 'Adequate' : 'Low Stock'}
            </div>
        </div>
    `).join('');
}

async function loadAllDonors() {
    try {
        const response = await fetch(`${API_BASE_URL}/donors/all`);
        const result = await response.json();

        if (response.ok) {
            displayAllDonors(result.donors);
        } else {
            console.error('Error loading donors:', result.error);
        }
    } catch (error) {
        console.error('Network error:', error);
    }
}

function displayAllDonors(donors) {
    const donorsTable = document.getElementById('donorsTable');
    
    if (donors.length === 0) {
        donorsTable.innerHTML = '<p>No donors registered yet.</p>';
        return;
    }
    
    donorsTable.innerHTML = `
        <table>
            <thead>
                <tr>
                    <th>Name</th>
                    <th>Blood Group</th>
                    <th>Location</th>
                    <th>Age</th>
                    <th>Phone</th>
                    <th>Health Status</th>
                    <th>Last Donation</th>
                </tr>
            </thead>
            <tbody>
                ${donors.map(donor => `
                    <tr>
                        <td>${donor.name}</td>
                        <td>${donor.blood_group}</td>
                        <td>${donor.location}</td>
                        <td>${donor.age}</td>
                        <td>${donor.phone}</td>
                        <td>${donor.health_status}</td>
                        <td>${donor.last_donation_date || 'Never'}</td>
                    </tr>
                `).join('')}
            </tbody>
        </table>
    `;
}

// Initialize navigation
document.querySelectorAll('.nav-link').forEach(link => {
    link.addEventListener('click', function(e) {
        e.preventDefault();
        const sectionId = this.getAttribute('href').substring(1);
        showSection(sectionId);
    });
});