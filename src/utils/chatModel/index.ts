import OpenAI from "openai";

const baseURL = "https://dashscope.aliyuncs.com/compatible-mode/v1";
const apiKey = (import.meta as any).env?.VITE_DASHSCOPE_API_KEY||"sk-1bf026aa714d47c48e3b6e4c67d08d97";
const model = "qwen-plus";
if (!apiKey) throw new Error("DASHSCOPE_API_KEY 未设置（请配置 VITE_DASHSCOPE_API_KEY）");

export class ChatModel {
  private client: any;
  public chat: {
    completions: {
      create: (args: any) => Promise<any>;
    };
  };

  constructor(init?: { apiKey?: string; baseURL?: string }) {
    const k = init?.apiKey ?? apiKey;
    const u = init?.baseURL ?? baseURL;
    this.client = new OpenAI({
      apiKey: k,
      baseURL: u,
      dangerouslyAllowBrowser: true,
    });
    this.chat = {
      completions: {
        create: (args: any) => this.client.chat.completions.create(args),
      },
    };
  }

  getClient() {
    return this.client;
  }

  async create(params: {
    messages: Array<{ role: string; content: string }>;
    model?: string;
    temperature?: number;
    [k: string]: any;
  }): Promise<any> {
    const {
      messages,
      model: mdl = model,
      temperature = 0.3,
      ...rest
    } = params;
    return await this.client.chat.completions.create({
      model: mdl,
      temperature,
      messages,
      ...rest,
    });
  }
}
export async function createChatCompletion(params: {
  messages: Array<{ role: string; content: string }>;
  model?: string;
  temperature?: number;
  [k: string]: any;
}) {
  return openai.create(params);
}

export const openai = new ChatModel();
export default openai;
