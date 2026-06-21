const API_BASE_URL = 'http://127.0.0.1:8000/api';

$(document).ready(function () {
    let currentAuthMode = 'login'; 
    let selectedImageId = null;

    checkAuthStatus();
    loadGallery();

    $('#logo-click').on('click', function() {
        loadGallery();
    });

    function checkAuthStatus() {
        const token = localStorage.getItem('token');
        const username = localStorage.getItem('username');
        if (token && username) {
            $('#auth-zone-logged-out').addClass('hidden');
            $('#auth-zone-logged-in').removeClass('hidden');
            $('#welcome-user').text(`Hola, @${username}`);
            $('#comment-form').removeClass('hidden');
            $('#comment-auth-warn').addClass('hidden');
        } else {
            $('#auth-zone-logged-out').removeClass('hidden');
            $('#auth-zone-logged-in').addClass('hidden');
            $('#comment-form').addClass('hidden');
            $('#comment-auth-warn').removeClass('hidden');
        }
    }

    $('#open-login-btn').on('click', function() { openAuthModal('login'); });
    $('#open-register-btn').on('click', function() { openAuthModal('register'); });
    $('#open-upload-btn').on('click', function() { $('#upload-modal').css('display', 'block'); });
    $('.close-modal').on('click', function() { $('.modal').css('display', 'none'); });

    function openAuthModal(mode) {
        currentAuthMode = mode;
        $('#auth-title').text(mode === 'login' ? 'Iniciar Sesión' : 'Crear Cuenta');
        $('#auth-submit-btn').text(mode === 'login' ? 'Ingresar' : 'Registrarse');
        $('#auth-error').addClass('hidden');
        $('#auth-modal').css('display', 'block');
    }

    $('#auth-form').on('submit', function(e) {
        e.preventDefault();
        const username = $('#auth-username').val();
        const password = $('#auth-password').val();
        const endpoint = currentAuthMode === 'login' ? '/auth/login' : '/auth/register';

        $.ajax({
            url: `${API_BASE_URL}${endpoint}`,
            type: 'POST',
            contentType: 'application/json',
            data: JSON.stringify({ username, password }),
            success: function(response) {
                if (currentAuthMode === 'login') {
                    localStorage.setItem('token', response.token);
                    localStorage.setItem('username', response.username);
                    localStorage.setItem('user_id', response.user_id);
                    $('.modal').css('display', 'none');
                    checkAuthStatus();
                } else {
                    alert("Cuenta creada con éxito. Ahora inicia sesión.");
                    openAuthModal('login');
                }
                $('#auth-form')[0].reset();
            },
            error: function(xhr) {
                const msg = xhr.responseJSON ? xhr.responseJSON.detail : "Error de comunicación.";
                $('#auth-error').text(msg).removeClass('hidden');
            }
        });
    });

    $('#logout-btn').on('click', function() {
        localStorage.clear();
        checkAuthStatus();
        loadGallery();
    });

    function loadGallery() {
        $('#loader').removeClass('hidden');
        const $grid = $('#masonry-grid').empty();

        $.ajax({
            url: `${API_BASE_URL}/images`,
            type: 'GET',
            success: function(response) {
                if (response.status === 'success') {
                    $.each(response.data, function(index, item) {
                        const $pinCard = $('<div>').addClass('pin-card').attr('data-id', item.id);
                        const $image = $('<img>').attr('src', item.url).attr('loading', 'lazy');
                        
                        $pinCard.append($image);
                        $grid.append($pinCard);

                        $pinCard.on('click', function() {
                            openDetailModal(item.id);
                        });
                    });
                }
            },
            complete: function() { $('#loader').addClass('hidden'); }
        });
    }

    function openDetailModal(imageId) {
        selectedImageId = imageId;
        const $commentsBox = $('#comments-box').empty();

        $.ajax({
            url: `${API_BASE_URL}/images/${imageId}`,
            type: 'GET',
            success: function(response) {
                const imgData = response.data;
                $('#detail-img').attr('src', imgData.url);
                $('#detail-likes-count').text(imgData.likes_count);

                if (imgData.comments.length === 0) {
                    $commentsBox.append($('<p>').text('No hay comentarios aún.').css('color', '#888'));
                } else {
                    $.each(imgData.comments, function(i, c) {
                        const $commentItem = $('<div>').addClass('comment-item');
                        const $userSpan = $('<strong>').text(`@${c.username}: `);
                        const $textSpan = $('<span>').text(c.content);
                        
                        $commentItem.append($userSpan).append($textSpan);
                        $commentsBox.append($commentItem);
                    });
                }
                $('#detail-modal').css('display', 'block');
            }
        });
    }


    $('#like-btn').off('click').on('click', function() {
        const token = localStorage.getItem('token');
        if (!token) return alert("Debes iniciar sesión para dar me gusta.");

        $.ajax({
            url: `${API_BASE_URL}/images/${selectedImageId}/like`,
            type: 'POST',
            headers: { 'Authorization': `Bearer ${token}` },
            success: function(response) {
                let currentLikes = parseInt($('#detail-likes-count').text());
                $('#detail-likes-count').text(response.action === 'liked' ? currentLikes + 1 : currentLikes - 1);
            }
        });
    });

    $('#comment-form').on('submit', function(e) {
        e.preventDefault();
        const token = localStorage.getItem('token');
        const content = $('#comment-input').val();

        $.ajax({
            url: `${API_BASE_URL}/images/${selectedImageId}/comment`,
            type: 'POST',
            contentType: 'application/json',
            headers: { 'Authorization': `Bearer ${token}` },
            data: JSON.stringify({ content }),
            success: function(response) {
                const c = response.comment;
                const $commentItem = $('<div>').addClass('comment-item');
                const $userSpan = $('<strong>').text(`@${c.username}: `);
                const $textSpan = $('<span>').text(c.content);
                
                $commentItem.append($userSpan).append($textSpan);
                
                if($('#comments-box p').length) $('#comments-box').empty();
                
                $('#comments-box').append($commentItem);
                $('#comment-input').val('');
                
                $('#comments-box').scrollTop($('#comments-box')[0].scrollHeight);
            }
        });
    });

    $('#upload-form').on('submit', function(e) {
        e.preventDefault();
        const formData = new FormData();
        formData.append('file', $('#file-input')[0].files[0]);

        $.ajax({
            url: `${API_BASE_URL}/images/upload`,
            type: 'POST',
            data: formData,
            processData: false,
            contentType: false,
            success: function() {
                $('.modal').css('display', 'none');
                loadGallery();
            }
        });
    });

    $('#file-input').on('change', function(e) {
        const file = e.target.files[0];
        if (file) {
            const reader = new FileReader();
            reader.onload = function(event) {
                $('#image-preview').attr('src', event.target.result);
                $('#preview-container').removeClass('hidden');
            };
            reader.readAsDataURL(file);
        }
    });
});