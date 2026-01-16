<script setup lang="ts">
import { ref } from "vue";
import runSingleAgentTest from "@/agent/singleAgent/test";

const question = ref("今天上海天气如何？并介绍这座城市");
const loading = ref(false);
const result = ref("");
const error = ref("");

async function run() {
  loading.value = true;
  result.value = "";
  error.value = "";
  try {
    await runSingleAgentTest(question.value, (delta: string) => {
      result.value += delta;
    });
  } catch (e: any) {
    error.value = e?.message || String(e);
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <div style="padding:16px">
    <a-typography-title :level="2">Vite + Vue + TS</a-typography-title>
    <a-space style="margin-top:12px">
      <a-input v-model:value="question" style="width: 480px" />
      <a-button type="primary" :loading="loading" @click="run">
        运行 runSingleAgent
      </a-button>
    </a-space>
    <div style="margin-top:16px">
      <a-alert v-if="error" type="error" :message="`错误：${error}`" show-icon />
      <a-card v-else title="结果">
        {{ result }}
      </a-card>
    </div>
  </div>
  </template>
