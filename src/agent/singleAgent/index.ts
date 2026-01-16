import openai from "../../utils/chatModel";

type Msg = { role: "user" | "assistant" | "tool" | "system"; content: string; tool_call_id?: string; tool_calls?: any[] };

const tools = [
  {
    type: "function",
    function: {
      name: "get_weather",
      description: "查询指定城市的当前天气",
      parameters: {
        type: "object",
        properties: {
          city: { type: "string", description: "城市名，如：上海" }
        },
        required: ["city"]
      }
    }
  },
  {
    type: "function",
    function: {
      name: "get_city_info",
      description: "查询城市的基础信息",
      parameters: {
        type: "object",
        properties: {
          name: { type: "string", description: "城市名，如：北京" }
        },
        required: ["name"]
      }
    }
  }
] as any[];

const executors: Record<string, (args: any) => any> = {
  get_weather: ({ city }) => ({
    city,
    temperature: 23.1,
    unit: "C",
    condition: "Sunny"
  }),
  get_city_info: ({ name }) => ({
    name,
    country: "CN",
    timezone: "Asia/Shanghai",
    population_estimate: 24000000
  })
};

export async function runSingleAgent(input: string) {
  const messages: Msg[] = [{ role: "user", content: input }];
    let first = await openai.create({ messages, tools, tool_choice: "auto" });
    console.log("第一次调用:", first);
  const choice = first?.choices?.[0];
  if (choice?.message?.tool_calls?.length) {
    messages.push({ role: "assistant", content:'', tool_calls: choice.message.tool_calls });
    for (const call of choice.message.tool_calls) {
      const name = call.function?.name;
      const args = JSON.parse(call.function?.arguments ?? "{}");
      const exec = executors[name] || (() => ({ error: "UNKNOWN_TOOL" }));
      const result = exec(args);
      messages.push({
        role: "tool",
        tool_call_id: call.id,
        content: JSON.stringify(result)
      });
    }
        const stream = await openai.create({ messages, stream: true });
        let acc = "";
        for await (const part of stream as any) {
          const c = part?.choices?.[0];
          const delta = c?.delta?.content ?? c?.message?.content ?? "";
          if (delta) {
            acc += delta;
            console.log(delta);
          }
        }
  
    return acc;
  }
  return choice?.message?.content ?? "";
}

export default runSingleAgent;
