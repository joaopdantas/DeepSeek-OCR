/* eslint-disable @typescript-eslint/no-explicit-any */
import { NextRequest, NextResponse } from "next/server";

export async function POST(request: NextRequest) {
  try {
    const formData = await request.formData();
    const file = formData.get("file") as File;
    const prompt = formData.get("prompt") as string;

    if (!file) {
      return NextResponse.json({ error: "No file provided" }, { status: 400 });
    }

    const pythonServerUrl =
      process.env.PYTHON_SERVER_URL || "http://localhost:5000";

    console.log(`Sending file to ${pythonServerUrl}/ocr:`, {
      fileName: file.name,
      fileSize: file.size,
      fileType: file.type,
    });

    const pythonFormData = new FormData();
    pythonFormData.append("file", file);
    pythonFormData.append(
      "prompt",
      prompt || "<image>\n<|grounding|>Convert the document to markdown."
    );

    const pythonResponse = await fetch(`${pythonServerUrl}/ocr`, {
      method: "POST",
      body: pythonFormData,
    });

    if (!pythonResponse.ok) {
      const errorText = await pythonResponse.text();
      console.error("Python server error:", errorText);
      return NextResponse.json(
        { error: `Python server error: ${errorText}` },
        { status: pythonResponse.status }
      );
    }

    const result = await pythonResponse.json();

    // ADD THIS: Log the full response
    console.log("Full Python response:", JSON.stringify(result, null, 2));

    // Check what we actually got
    if (result.status === "success") {
      if (result.result) {
        console.log(
          "Single page result:",
          result.result.substring(0, 100) + "..."
        );
        return NextResponse.json({ result: result.result });
      } else if (result.results) {
        // Multi-page PDF
        console.log(`Multi-page result: ${result.total_pages} pages`);
        const combinedText = result.results
          .map((r: any) => r.text)
          .join("\n\n---\n\n");
        return NextResponse.json({ result: combinedText });
      }
    }

    // If we get here, something unexpected happened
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
