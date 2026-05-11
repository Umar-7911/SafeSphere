/**
 * SafeSphere Geolocation Utility
 * Centralized logic for location fetching and tracking.
 */

window.SafeSphereLocation = {
    current: null,
    watchId: null,

    /**
     * Fetch current position. 
     * IMPORTANT: Should be called from a user-initiated event (click) to ensure permission prompt.
     */
    async get() {
        console.log("[SafeSphereLocation] Requesting current position...");
        return new Promise((resolve, reject) => {
            if (!navigator.geolocation) {
                console.error("[SafeSphereLocation] Geolocation not supported by browser.");
                reject(new Error("Geolocation not supported by this browser."));
                return;
            }

            navigator.geolocation.getCurrentPosition(
                (position) => {
                    this.current = {
                        lat: position.coords.latitude,
                        lng: position.coords.longitude,
                        accuracy: position.coords.accuracy,
                        timestamp: position.timestamp
                    };
                    console.log("[SafeSphereLocation] Position acquired:", this.current);
                    resolve(this.current);
                },
                (error) => {
                    console.warn("[SafeSphereLocation] Error acquiring position:", error.message);
                    reject(error);
                },
                {
                    enableHighAccuracy: true,
                    timeout: 15000,
                    maximumAge: 0
                }
            );
        });
    },

    /**
     * Start watching position updates.
     */
    watch(onSuccess, onError) {
        console.log("[SafeSphereLocation] Starting location watch...");
        if (this.watchId) {
            navigator.geolocation.clearWatch(this.watchId);
        }

        this.watchId = navigator.geolocation.watchPosition(
            (position) => {
                this.current = {
                    lat: position.coords.latitude,
                    lng: position.coords.longitude,
                    accuracy: position.coords.accuracy,
                    timestamp: position.timestamp
                };
                console.log("[SafeSphereLocation] Position update:", this.current);
                if (onSuccess) onSuccess(this.current);
            },
            (error) => {
                console.warn("[SafeSphereLocation] Watch error:", error.message);
                if (onError) onError(error);
            },
            {
                enableHighAccuracy: true,
                timeout: 15000,
                maximumAge: 0
            }
        );
        return this.watchId;
    },

    /**
     * Stop watching position.
     */
    stopWatch() {
        if (this.watchId) {
            console.log("[SafeSphereLocation] Stopping location watch.");
            navigator.geolocation.clearWatch(this.watchId);
            this.watchId = null;
        }
    },

    /**
     * Format coordinates for display.
     */
    format(coords) {
        if (!coords || coords.lat === undefined) return "Unknown Location";
        const latDir = coords.lat >= 0 ? "N" : "S";
        const lngDir = coords.lng >= 0 ? "E" : "W";
        return `${Math.abs(coords.lat).toFixed(5)}° ${latDir}, ${Math.abs(coords.lng).toFixed(5)}° ${lngDir}`;
    },

    /**
     * Helper to get CSRF token from cookies (standard Django practice)
     */
    getCsrfToken() {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, 10) === 'csrftoken=') {
                    cookieValue = decodeURIComponent(cookie.substring(10));
                    break;
                }
            }
        }
        return cookieValue;
    }
};
