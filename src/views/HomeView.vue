<script setup lang="ts">
import SquareCardComponent from "@/components/SquareCardComponent.vue";
import {
  IonButton,
  IonCard,
  IonCardContent,
  IonCardHeader,
  IonCardSubtitle,
  IonCardTitle,
  IonContent,
  IonIcon,
  IonInput,
  IonInputPasswordToggle,
  IonPage,
  IonSpinner,
  type ScrollCustomEvent,
  useIonRouter,
} from "@ionic/vue";
import { onMounted, ref } from "vue";
import HeaderComponent from "@/components/HeaderComponent.vue";
import HeaderBannerComponent from "@/components/HeaderBannerComponent.vue";
import { useNavigationStore } from "@/stores/navigation.ts";
import {
  alertCircleOutline,
  calendarOutline,
  constructOutline,
  earthOutline,
  footballOutline,
  logInOutline,
  newspaperOutline,
  settingsOutline,
  trashBinOutline,
} from "ionicons/icons";
import { DevModeService } from "@/services/DevModeService.ts";
import LoadingComponent from "@/components/LoadingComponent.vue";

const router = useIonRouter();
const navigationStore = useNavigationStore();

const currentDate = new Date().toLocaleDateString("de-DE", {
  day: "2-digit",
  month: "long",
  year: "numeric",
  weekday: "long",
});

const showToolbar = ref<boolean>(false);
const handleScroll = (evt: ScrollCustomEvent) => {
  const scrollTop = evt.detail.scrollTop;
  showToolbar.value = scrollTop > 25;
};

const openPage = (url: string) => {
  router.push(url);
};

const iconMapping: Record<string, any> = {
  earthOutline,
  newspaperOutline,
  footballOutline,
  trashBinOutline,
  calendarOutline,
};

const loading = ref<boolean>(false);
const devModeEnabled = ref<boolean>(false);
const passphrase = ref<string>("");
const isAuthenticating = ref<boolean>(false);
const loginError = ref<string>("");

const login = async () => {
  if (!passphrase.value.trim()) {
    loginError.value = "Bitte geben Sie ein Passwort ein.";
    return;
  }

  isAuthenticating.value = true;
  loginError.value = "";

  try {
    await DevModeService.authenticateDevMode(passphrase.value);
    devModeEnabled.value = false;
    // eslint-disable-next-line @typescript-eslint/no-unused-vars
  } catch (error) {
    loginError.value =
      "Ungültiges Passwort. Bitte überprüfen Sie Ihre Eingabe.";
  } finally {
    isAuthenticating.value = false;
  }
};

onMounted(async () => {
  try {
    loading.value = true;
    devModeEnabled.value = await DevModeService.isDevModeEnabled();
    loading.value = false;
  } catch (e) {
    loading.value = false;
    console.error(e);
  }
});
</script>

<template>
  <IonPage>
    <LoadingComponent :loading="loading" />

    <template v-if="devModeEnabled">
      <IonContent class="ion-padding dev-mode-content">
        <div class="dev-mode-wrapper">
          <IonCard class="dev-mode-card">
            <IonCardHeader class="ion-text-center">
              <div class="dev-mode-icon-wrapper">
                <IonIcon :icon="constructOutline" class="dev-mode-icon" />
              </div>
              <IonCardTitle class="dev-mode-title"
                >850 Jahre Dahenfeld</IonCardTitle
              >
              <IonCardSubtitle class="dev-mode-subtitle">
                Wir sind auch aufgeregt und bald ist es auch soweit. Wir bitten
                noch um etwas Geduld, bevor wir gemeinsam auf digitale Art und
                Weise das 850-jährige Jubiläum feiern.
              </IonCardSubtitle>
            </IonCardHeader>

            <IonCardContent>
              <form @submit.prevent="login" class="dev-mode-form">
                <IonInput
                  type="password"
                  label="Passwort"
                  label-placement="floating"
                  fill="outline"
                  v-model="passphrase"
                  placeholder="Passwort eingeben"
                  :disabled="isAuthenticating"
                  @ionInput="loginError = ''"
                  class="dev-mode-input"
                >
                  <IonInputPasswordToggle slot="end" />
                </IonInput>

                <div v-if="loginError" class="dev-mode-error">
                  <IonIcon :icon="alertCircleOutline" />
                  <span>{{ loginError }}</span>
                </div>

                <IonButton
                  expand="block"
                  type="submit"
                  class="dev-mode-button"
                  :disabled="isAuthenticating"
                >
                  <IonSpinner v-if="isAuthenticating" name="crescent" />
                  <template v-else>
                    <IonIcon slot="start" :icon="logInOutline" />
                    Anmelden
                  </template>
                </IonButton>
              </form>
            </IonCardContent>
          </IonCard>
        </div>
      </IonContent>
    </template>

    <template v-if="!devModeEnabled">
      <HeaderComponent
        class="header"
        title="Dahenfeld"
        :hidden="!showToolbar"
        :hideBackButton="true"
      />

      <IonIcon
        :icon="settingsOutline"
        class="settings"
        :class="{ settings__white: showToolbar }"
        @click="openPage('/einstellungen')"
      />

      <IonContent @ionScroll="handleScroll" :scrollEvents="true">
        <HeaderBannerComponent backgroundImageUrl="/imgs/background8.jpg">
          <div class="container info-container">
            <div class="info-container__title">
              <h1>Dahenfeld</h1>
              <h2>Eine starke Dorfgemeinschaft</h2>
            </div>
            <div class="info-container__current-date">
              {{ currentDate }}
            </div>
          </div>
        </HeaderBannerComponent>

        <div class="ion-padding container">
          <div class="grid">
            <SquareCardComponent
              v-for="item of navigationStore.navigationItems"
              :key="item.path"
              :title="item.title"
              :backgroundColor="item.backgroundColor"
              :image="item.image"
              :icon="iconMapping[item.icon]"
              @click="openPage(item.path)"
            />
          </div>
        </div>
      </IonContent>
    </template>
  </IonPage>
</template>

<style lang="scss" scoped>
.header {
  position: fixed;
}

.settings {
  font-size: 32px;
  position: fixed;
  top: 12px;
  right: 12px;
  z-index: 999;
  color: #000;
  padding-top: env(safe-area-inset-top);

  &__white {
    color: #fff;
  }
}

.info-container {
  z-index: 2;
  display: flex;
  height: 100%;
  flex-direction: column;
  justify-content: space-between;
  position: relative;
  padding-top: env(safe-area-inset-top);

  &__title {
    h1 {
      margin: 0;
      font-size: 16px;
      font-weight: bold;
      padding-top: 16px;
    }

    h2 {
      margin: 0;
      font-size: 12px;
    }
  }

  &__current-date {
    color: #fff;
    text-align: right;
    padding-bottom: 8px;
    font-size: 12px;
  }
}

.grid {
  display: grid;
  gap: 16px;
  justify-content: center;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  max-width: calc((500px * 4) + (16px * 3));
  margin: 0 auto;
}

.dev-mode-content {
  --background: var(--ion-background-color, #f4f5f8);
}

.dev-mode-wrapper {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 100%;
  padding: 16px 8px;
}

.dev-mode-card {
  width: 100%;
  max-width: 420px;
  border-radius: 16px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.08);
}

.dev-mode-icon-wrapper {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 64px;
  height: 64px;
  border-radius: 50%;
  background: var(--ion-color-primary-tint, #293358);
  margin: auto;
}

.dev-mode-icon {
  font-size: 32px;
  color: #fff;
}

.dev-mode-title {
  font-size: 20px;
  font-weight: 700;
  color: var(--ion-color-primary, #111c45);
}

.dev-mode-subtitle {
  font-size: 14px;
  color: var(--ion-color-medium, #666);
  margin-top: 6px;
  line-height: 1.4;
}

.dev-mode-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
  margin-top: 8px;
}

.dev-mode-input {
  --border-radius: 8px;
}

.dev-mode-error {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  border-radius: 8px;
  background-color: rgba(var(--ion-color-danger-rgb, 235, 68, 90), 0.1);
  color: var(--ion-color-danger, #eb445a);
  font-size: 13px;
  font-weight: 500;

  ion-icon {
    font-size: 18px;
    flex-shrink: 0;
  }
}

.dev-mode-button {
  --border-radius: 8px;
  margin-top: 4px;
  font-weight: 600;
}
</style>
