<script setup lang="ts">
import {
  IonApp,
  IonRouterOutlet,
  useBackButton,
  useIonRouter,
} from "@ionic/vue";

import { NavigationService } from "@/services/NavigationService.ts";
import { onMounted } from "vue";
import { useRoute } from "vue-router";
import { App } from "@capacitor/app";
import { Capacitor } from "@capacitor/core";
import { FirebaseMessaging } from "@capacitor-firebase/messaging";
import { Device } from "@capacitor/device";
import { NotificationService } from "@/services/NotificationService.ts";

const route = useRoute();
const router = useIonRouter();

useBackButton(10, () => {
  const currentRoute = route.fullPath;
  if (currentRoute === "/") {
    App.exitApp();
  } else {
    router.back();
  }
});

const saveNotificationToken = async (tokenValue: string) => {
  const existingToken = localStorage.getItem("notificationToken");
  if (existingToken !== tokenValue) {
    localStorage.setItem("notificationToken", tokenValue);
    const deviceInfo = await Device.getInfo();
    NotificationService.createNotificationSettings({
      registration_id: tokenValue,
      os: deviceInfo.platform,
    });
  }
};

const handlePushNotification = async () => {
  if (Capacitor.isPluginAvailable("FirebaseMessaging")) {
    const permStatus = await FirebaseMessaging.checkPermissions();

    if (permStatus.receive === "prompt") {
      await FirebaseMessaging.requestPermissions();
    }

    try {
      const { token } = await FirebaseMessaging.getToken();
      if (token) {
        await saveNotificationToken(token);
      }
    } catch (error) {
      console.error("Error retrieving FCM token:", error);
    }

    await FirebaseMessaging.addListener("tokenReceived", async (event) => {
      await saveNotificationToken(event.token);
    });

    await FirebaseMessaging.addListener(
      "notificationActionPerformed",
      (notification) => {
        const data = notification.notification.data as
          | { type?: string }
          | undefined;

        // Navigate to a specific page depending on the type
        if (data && data.type) {
          switch (data.type) {
            case "Event":
              router.push("/veranstaltungen");
              break;
            case "WasteResidual":
            case "WasteOrganic":
            case "WastePaper":
            case "WastePollutants":
            case "WastePlastic":
              router.push("/abfalltermine");
              break;
            case "GelweBlaettle":
              router.push("/gelwe-blaettle");
          }
        }
      },
    );
  }
};

// Needed that the App is opened automatically when installed
const handleAppUrlLink = () => {
  App.addListener("appUrlOpen", (event) => {
    const url = new URL(event.url);
    router.push(url.pathname + url.search + url.hash);
  });
};

onMounted(() => {
  NavigationService.loadNavigation();
  handlePushNotification();
  handleAppUrlLink();
});
</script>

<template>
  <IonApp>
    <IonRouterOutlet />
  </IonApp>
</template>
