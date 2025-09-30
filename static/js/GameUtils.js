/**
 * 游戏通用工具函数
 */

window.GameUtils = {
    /**
     * 显示加载动画
     */
    showLoading: function(message = '正在处理中...') {
        const overlay = document.getElementById('loading-overlay');
        if (overlay) {
            const textElement = overlay.querySelector('.text-warning');
            if (textElement) {
                textElement.textContent = message;
            }
            overlay.style.display = 'flex';
        }
    },

    /**
     * 隐藏加载动画
     */
    hideLoading: function() {
        const overlay = document.getElementById('loading-overlay');
        if (overlay) {
            overlay.style.display = 'none';
        }
    },

    /**
     * 显示错误消息
     */
    showError: function(message) {
        // 使用Bootstrap toast或者alert
        alert('错误：' + message);
    },

    /**
     * 显示成功消息
     */
    showSuccess: function(message) {
        // 使用Bootstrap toast或者alert
        alert('成功：' + message);
    },

    /**
     * 验证图片文件
     */
    validateImageFile: function(file) {
        const allowedTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif'];
        const maxSize = 16 * 1024 * 1024; // 16MB

        if (!allowedTypes.includes(file.type)) {
            return {
                valid: false,
                error: '不支持的文件格式，请上传 JPG、PNG 或 GIF 格式的图片'
            };
        }

        if (file.size > maxSize) {
            return {
                valid: false,
                error: '文件大小不能超过 16MB'
            };
        }

        return { valid: true };
    }
};