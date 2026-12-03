<script setup lang="ts">
import { ref } from "vue";
import type { VirtualTourStation } from "@/services/VirtualTourService.ts";
import { IonCol, IonGrid, IonIcon, IonRow, useIonRouter } from "@ionic/vue";
import { informationCircleOutline } from "ionicons/icons";
import HeaderBannerComponent from "@/components/HeaderBannerComponent.vue";

type Props = {
  virtualTourStations: VirtualTourStation[];
};
const props = defineProps<Props>();

const router = useIonRouter();
const activeCopyrightStationId = ref<number | null>(null);

const toggleCopyright = (id: number) => {
  activeCopyrightStationId.value =
    activeCopyrightStationId.value === id ? null : id;
};

const openStationDetail = (id: number) => {
  router.push(`/historischer-rundgang/${id}`);
};
</script>

<template>
  <div class="container">
    <ion-grid>
      <ion-row>
        <template
          v-for="station of props.virtualTourStations"
          :key="station.id"
        >
          <ion-col size="12">
            <HeaderBannerComponent
              :backgroundImageUrl="station.images[0]?.image ?? ''"
              class="virtual-tour-station"
              @click="openStationDetail(station.id)"
            >
              <div
                class="virtual-tour-station__id-container"
                :class="[`station-category__${station.category}`]"
              >
                {{ station.id }}
              </div>
              <div class="container">
                <div class="virtual-tour-station__info">
                  <div class="virtual-tour-station__info__name">
                    <h1>{{ station.title }}</h1>
                    <h2>{{ station.subTitle }}</h2>
                  </div>
                  <div
                    v-if="station.images[0]?.copyright"
                    class="virtual-tour-station__info__image-copyright"
                    :class="{
                      'is-active': activeCopyrightStationId === station.id,
                    }"
                    tabindex="0"
                    role="button"
                    :aria-label="`Copyright: ${station.images[0].copyright}`"
                    @click.stop="toggleCopyright(station.id)"
                    @blur="activeCopyrightStationId = null"
                  >
                    <ion-icon
                      :icon="informationCircleOutline"
                      class="virtual-tour-station__info__image-copyright-icon"
                    />
                    <div
                      class="virtual-tour-station__info__image-copyright-tooltip"
                    >
                      Foto: {{ station.images[0].copyright }}
                    </div>
                  </div>
                </div>
              </div>
            </HeaderBannerComponent>
          </ion-col>
        </template>
      </ion-row>
    </ion-grid>
  </div>
</template>

<style scoped lang="scss">
.card-image {
  background-size: cover;
  background-position: center;
  height: 200px;
  position: relative;
}

.container {
  z-index: 2;
}

.virtual-tour-station {
  display: flex;
  align-items: end;
  cursor: pointer;

  &__id-container {
    position: absolute;
    top: calc(var(--bs-gutter-x) * 0.5);
    left: calc(var(--bs-gutter-x) * 0.5);
    width: 35px;
    height: 35px;
    border-radius: 20px;
    text-align: center;
    font-size: 18px;
    font-weight: bolder;
    padding-top: 2px;
  }

  &__info {
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    color: #fff;
    font-weight: bold;
    font-size: 1.25rem;
    gap: 16px;
    margin-bottom: 8px;

    &__name {
      h1 {
        font-size: 1.25rem;
        font-weight: bold;
        margin: 0;
      }

      h2 {
        margin: 0;
        font-weight: normal;
        font-size: 1rem;
      }
    }

    &__image-copyright {
      position: relative;
      display: inline-flex;
      align-items: center;
      justify-content: flex-end;
      outline: none;

      &-icon {
        font-size: 1.3rem;
        cursor: pointer;
        opacity: 0.85;
        transition: opacity 0.2s ease;

        &:hover {
          opacity: 1;
        }
      }

      &-tooltip {
        display: none;
        position: absolute;
        bottom: calc(100% + 6px);
        right: 0;
        width: 200px;
        background: rgba(0, 0, 0, 0.85);
        backdrop-filter: blur(4px);
        color: #fff;
        padding: 6px 10px;
        border-radius: 4px;
        font-size: 0.75rem;
        font-weight: normal;
        line-height: 1.35;
        text-align: left;
        white-space: normal;
        word-break: break-word;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
        z-index: 10;
        pointer-events: none;
      }

      &:hover &-tooltip,
      &:focus-within &-tooltip,
      &.is-active &-tooltip {
        display: block;
      }
    }
  }
}
</style>
