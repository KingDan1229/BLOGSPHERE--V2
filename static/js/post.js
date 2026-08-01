/* ====================================================================
   post.js
   Progressive-enhancement for the post detail page: likes and comments
   update in place via fetch() instead of doing a full page reload, so
   the page never jumps back to the top. If JS is unavailable or a
   fetch call fails, the forms fall back to their normal server-side
   POST + redirect behavior (defined in routes/posts.py and
   routes/comments.py) - nothing on the server side is JS-only.
   ==================================================================== */

document.addEventListener('DOMContentLoaded', function () {

    // ---------------------------------------------------------------
    // Like button
    // ---------------------------------------------------------------
    const likeForm = document.getElementById('likeForm');

    if (likeForm) {
        likeForm.addEventListener('submit', function (e) {
            e.preventDefault();

            fetch(likeForm.action, {
                method: 'POST',
                headers: { 'X-Requested-With': 'fetch' },
            })
                .then(function (res) { return res.json(); })
                .then(function (data) {
                    const likeBtn = document.getElementById('likeBtn');
                    const likeIcon = document.getElementById('likeIcon');
                    const likeCount = document.getElementById('likeCount');

                    likeBtn.classList.toggle('liked', data.liked);
                    likeIcon.classList.toggle('bi-heart', !data.liked);
                    likeIcon.classList.toggle('bi-heart-fill', data.liked);
                    likeCount.textContent = data.like_count;
                })
                .catch(function () {
                    // Fetch failed (e.g. offline) - fall back to a normal submit.
                    likeForm.submit();
                });
        });
    }

    // ---------------------------------------------------------------
    // Add comment
    // ---------------------------------------------------------------
    const commentForm = document.getElementById('commentForm');
    const commentList = document.getElementById('commentList');

    if (commentForm && commentList) {
        commentForm.addEventListener('submit', function (e) {
            e.preventDefault();

            const input = document.getElementById('commentInput');
            const formData = new FormData(commentForm);

            fetch(commentForm.action, {
                method: 'POST',
                headers: { 'X-Requested-With': 'fetch' },
                body: formData,
            })
                .then(function (res) { return res.json().then(function (data) { return { ok: res.ok, data: data }; }); })
                .then(function (result) {
                    if (!result.ok) {
                        alert(result.data.error || 'Could not post your comment.');
                        return;
                    }

                    const noComments = document.getElementById('noCommentsMsg');
                    if (noComments) noComments.remove();

                    commentList.insertAdjacentHTML('afterbegin', result.data.html);
                    updateCommentCounts(result.data.comment_count);
                    input.value = '';
                })
                .catch(function () {
                    commentForm.submit();
                });
        });
    }

    // ---------------------------------------------------------------
    // Delete comment (event delegation - also covers comments added
    // dynamically above, since they share the same .comment-delete-form class)
    // ---------------------------------------------------------------
    if (commentList) {
        commentList.addEventListener('submit', function (e) {
            const form = e.target.closest('.comment-delete-form');
            if (!form) return;

            // Respect the confirm() dialog on the form's onsubmit attribute:
            // if the user cancelled it, the submit event is already prevented.
            if (e.defaultPrevented) return;
            e.preventDefault();

            fetch(form.action, {
                method: 'POST',
                headers: { 'X-Requested-With': 'fetch' },
            })
                .then(function (res) { return res.json().then(function (data) { return { ok: res.ok, data: data }; }); })
                .then(function (result) {
                    if (!result.ok) {
                        alert(result.data.error || 'Could not delete comment.');
                        return;
                    }

                    const commentItem = form.closest('.comment-item');
                    if (commentItem) commentItem.remove();
                    updateCommentCounts(result.data.comment_count);

                    if (result.data.comment_count === 0) {
                        commentList.insertAdjacentHTML(
                            'beforeend',
                            '<p class="text-muted" id="noCommentsMsg">No comments yet. Be the first to share your thoughts!</p>'
                        );
                    }
                })
                .catch(function () {
                    form.submit();
                });
        });
    }

    function updateCommentCounts(count) {
        const heading = document.getElementById('commentCountHeading');
        const badge = document.getElementById('commentCountNum');
        if (badge) badge.textContent = count;
        if (heading) {
            heading.innerHTML = '<i class="bi bi-chat-dots"></i> ' + count + ' Comment' + (count === 1 ? '' : 's');
        }
    }
});
