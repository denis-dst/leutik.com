// auth_helper.js
function updateAuthUI() {
    const token = localStorage.getItem('token');
    const authBtn = document.getElementById('auth-btn');
    const navLinks = document.querySelector('.nav-links');
    
    if (token) {
        // User is logged in
        if (authBtn) {
            authBtn.innerText = "Logout";
            authBtn.href = "#";
            authBtn.onclick = (e) => {
                e.preventDefault();
                localStorage.removeItem('token');
                localStorage.removeItem('userId');
                localStorage.removeItem('userRole');
                window.location.reload();
            };
        }
        
        // Add "My Dashboard" for admins/organizers
        const role = localStorage.getItem('userRole');
        if (role !== 'buyer' && navLinks && !document.getElementById('dash-link')) {
            const dashLink = document.createElement('a');
            dashLink.id = 'dash-link';
            dashLink.href = '/admin';
            dashLink.innerText = 'EO Dashboard';
            navLinks.appendChild(dashLink);
        }
    } else {
        // User is not logged in
        if (authBtn) {
            authBtn.innerText = "Sign In";
            authBtn.href = "/login";
            authBtn.onclick = null;
        }
    }
}

document.addEventListener('DOMContentLoaded', updateAuthUI);
