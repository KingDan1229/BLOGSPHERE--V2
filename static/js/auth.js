/* ====================================================================
   auth.js
   Progressive-enhancement, client-side validation for the login and
   signup forms. This is a convenience layer only - the real,
   authoritative validation happens server-side in routes/auth.py, so
   the app stays secure even if JavaScript is disabled or bypassed.
   ==================================================================== */

document.addEventListener('DOMContentLoaded', function () {

    const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

    function setFieldError(inputId, errorId, message) {
        const input = document.getElementById(inputId);
        const errorEl = document.getElementById(errorId);
        if (!input || !errorEl) return;

        if (message) {
            input.classList.add('field-error');
            errorEl.textContent = message;
            errorEl.classList.remove('hide');
            errorEl.classList.add('show');
        } else {
            input.classList.remove('field-error');
            errorEl.classList.remove('show');
            errorEl.classList.add('hide');
        }
    }

    // ---------------------------------------------------------------
    // Login form
    // ---------------------------------------------------------------
    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        loginForm.addEventListener('submit', function (e) {
            let valid = true;

            const username = document.getElementById('username').value.trim();
            const email = document.getElementById('email').value.trim();
            const password = document.getElementById('password').value;

            if (!username) {
                setFieldError('username', 'checkUsername', 'Please enter your username.');
                valid = false;
            } else {
                setFieldError('username', 'checkUsername', '');
            }

            if (!email || !EMAIL_PATTERN.test(email)) {
                setFieldError('email', 'checkEmail', 'Please enter a valid email address.');
                valid = false;
            } else {
                setFieldError('email', 'checkEmail', '');
            }

            if (!password) {
                setFieldError('password', 'checkPassword', 'Please enter your password.');
                valid = false;
            } else {
                setFieldError('password', 'checkPassword', '');
            }

            if (!valid) e.preventDefault();
        });
    }

    // ---------------------------------------------------------------
    // Signup form
    // ---------------------------------------------------------------
    const signupForm = document.getElementById('signupForm');
    if (signupForm) {
        signupForm.addEventListener('submit', function (e) {
            let valid = true;

            const fullName = document.getElementById('fullName').value.trim();
            const username = document.getElementById('username').value.trim();
            const email = document.getElementById('email').value.trim();
            const password = document.getElementById('password').value;
            const confirmPassword = document.getElementById('confirmPassword').value;

            if (!fullName) {
                setFieldError('fullName', 'checkFullName', 'Please enter your full name.');
                valid = false;
            } else {
                setFieldError('fullName', 'checkFullName', '');
            }

            if (!username) {
                setFieldError('username', 'checkUsername', 'Please enter your username.');
                valid = false;
            } else {
                setFieldError('username', 'checkUsername', '');
            }

            if (!email || !EMAIL_PATTERN.test(email)) {
                setFieldError('email', 'checkEmail', 'Please enter a valid email address.');
                valid = false;
            } else {
                setFieldError('email', 'checkEmail', '');
            }

            if (password.length < 8) {
                setFieldError('password', 'checkPassword', 'Password must be at least 8 characters.');
                valid = false;
            } else {
                setFieldError('password', 'checkPassword', '');
            }

            if (!confirmPassword || confirmPassword !== password) {
                setFieldError('confirmPassword', 'checkConfirmPassword', 'Passwords do not match.');
                valid = false;
            } else {
                setFieldError('confirmPassword', 'checkConfirmPassword', '');
            }

            if (!valid) e.preventDefault();
        });
    }
});
