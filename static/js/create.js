/* ====================================================================
   create.js
   Progressive-enhancement, client-side validation for the create/edit
   post form. Mirrors the server-side checks in routes/posts.py so
   users get instant feedback, but the server remains the source of
   truth for validation.
   ==================================================================== */

document.addEventListener('DOMContentLoaded', function () {
    const form = document.getElementById('createPostForm');
    if (!form) return;

    function toggleInvalid(input, isInvalid) {
        if (!input) return;
        input.classList.toggle('is-invalid', isInvalid);
    }

    form.addEventListener('submit', function (e) {
        let valid = true;

        const title = document.getElementById('postTitle');
        const category = document.getElementById('postCategory');
        const content = document.getElementById('postContent');

        if (!title.value.trim()) {
            toggleInvalid(title, true);
            valid = false;
        } else {
            toggleInvalid(title, false);
        }

        if (!category.value) {
            toggleInvalid(category, true);
            valid = false;
        } else {
            toggleInvalid(category, false);
        }

        if (!content.value.trim()) {
            toggleInvalid(content, true);
            valid = false;
        } else {
            toggleInvalid(content, false);
        }

        if (!valid) {
            e.preventDefault();
        }
    });

    // Reset button also clears any lingering validation styling.
    form.addEventListener('reset', function () {
        form.querySelectorAll('.is-invalid').forEach(function (el) {
            el.classList.remove('is-invalid');
        });
    });
});
