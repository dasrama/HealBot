import { createApp, ref, onMounted } from "vue";

createApp({
  setup() {
    const user = ref(null);
    const loading = ref(true);
    const error = ref(null);

    async function fetchMe() {
      loading.value = true;
      error.value = null;

      try {
        const res = await fetch("/me", {
          credentials: "same-origin"
        });

        if (res.status === 200) {
          const j = await res.json();
          user.value = j.user;
        } else {
          user.value = null;
        }

      } catch (e) {
        console.error(e);
        error.value = "Network error";
      } finally {
        loading.value = false;
      }
    }

    function login() {
      window.location.href = "/login";
    }

    async function logout() {
      await fetch("/api/logout", {
        method: "POST",
        credentials: "same-origin"
      });

      user.value = null;
    }

    onMounted(fetchMe);

    return {
      user,
      loading,
      error,
      login,
      logout,
      fetchMe
    };
  },

  template: `
    <div class="container">
      <h1>HealBot</h1>

      <div v-if="loading">
        Checking session...
      </div>

      <div v-else>

        <div v-if="user">

          <div class="card">

            <img
              v-if="user.avatar"
              :src="'https://cdn.discordapp.com/avatars/' + user.id + '/' + user.avatar + '.png'"
              class="avatar"
            >

            <div class="meta">
              <div class="name">
                {{ user.username }}#{{ user.discriminator }}
              </div>

              <div class="id">
                ID: {{ user.id }}
              </div>
            </div>

          </div>

          <div class="actions">
            <button @click="logout">Logout</button>
            <button @click="fetchMe">Refresh</button>
          </div>

        </div>

        <div v-else>
          <p>You are not logged in.</p>
          <button @click="login">
            Login with Discord
          </button>
        </div>

      </div>

      <div v-if="error" class="error">
        {{ error }}
      </div>

    </div>
  `
}).mount("#app");
