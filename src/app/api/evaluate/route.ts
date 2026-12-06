import { NextRequest, NextResponse } from "next/server";
import { evaluateContrast } from "@/lib/ui-quality";

export async function POST(request: NextRequest) {
  try {
    const body = (await request.json()) as { foreground?: string; background?: string };
    if (!body.foreground || !body.background) {
      return NextResponse.json(
        { error: "Both 'foreground' and 'background' hex colors are required." },
        { status: 400 }
      );
    }
    const result = evaluateContrast(body.foreground, body.background);
    return NextResponse.json(result);
  } catch (err) {
    const message = err instanceof Error ? err.message : "Invalid request payload";
    return NextResponse.json({ error: message }, { status: 400 });
  }
}
