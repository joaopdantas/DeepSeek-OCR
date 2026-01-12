/* eslint-disable @typescript-eslint/no-explicit-any */
import { NextRequest, NextResponse } from "next/server";
import { Agent, setGlobalDispatcher } from "undici";

// Make sure this runs in the Node.js runtime
export const runtime = "nodejs";

// Disable / extend undici timeouts so long OCR jobs don't fail
setGlobalDispatcher(
  new Agent({
    headersTimeout: 0, // 0 = no timeout waiting for response headers
    bodyTimeout: 0,    // 0 = no timeout while reading the body
  })
);

export async function POST(request: NextRequest) {
  try {
    const formData = await request.formData();
    const file = formData.get("file") as File;
    const prompt = formData.get("prompt") as string;

    if (!file) {
      return NextResponse.json({ error: "No file provided" }, { status: 400 });
    }

    const pythonServerUrl =
      process.env.PYTHON_SERVER_URL || "http://127.0.0.1:5000";

    console.log(`Sending file to ${pythonServerUrl}/ocr:`, {
      fileName: file.name,
      fileSize: file.size,
      fileType: file.type,
    });

    const pythonFormData = new FormData();
    pythonFormData.append("file", file);
    pythonFormData.append(
      "prompt",
      prompt ||
        "<image>\n<|grounding|>Convert the document to markdown."
    );

    const pythonResponse = await fetch(`${pythonServerUrl}/ocr`, {
      method: "POST",
      body: pythonFormData,
      // This flag is sometimes needed with Node 18+/20 streaming
      // @ts-ignore
      duplex: "half",
    });

    if (!pythonResponse.ok) {
      const errorText = await pythonResponse.text().catch(() => "");
      console.error("Python server error:", pythonResponse.status, errorText);
      return NextResponse.json(
        { error: `Python server error: ${errorText}` },
        { status: pythonResponse.status }
      );
    }

    const result = await pythonResponse.json();

    console.log("Full Python response:", JSON.stringify(result, null, 2));

    if (result.status === "success") {
      if (result.result) {
        console.log(
          "Single page result:",
          result.result.substring(0, 100) + "..."
        );
        return NextResponse.json({ result: result.result });
      } else if (result.results) {
        console.log(`Multi-page result: ${result.total_pages} pages`);
        const combinedText = result.results
          .map((r: any) => r.text)
          .join("\n\n---\n\n");
        return NextResponse.json({ result: combinedText });
      }
    }

    console.error("Unexpected response structure:", result);
    return NextResponse.json(
      {
        error: "Unexpected response from OCR service",
        debug: result,
      },
      { status: 500 }
    );
  } catch (error) {
    console.error("Error processing request:", error);
    return NextResponse.json(
      {
        error:
          error instanceof Error ? error.message : "Unknown error occurred",
      },
      { status: 500 }
    );
  }
}
