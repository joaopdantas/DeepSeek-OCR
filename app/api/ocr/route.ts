import { NextRequest, NextResponse } from "next/server";

export async function POST(request: NextRequest) {
  try {
    const formData = await request.formData();
    const file = formData.get("file") as File;
    const prompt = formData.get("prompt") as string;

    if (!file) {
      return NextResponse.json({ error: "No file provided" }, { status: 400 });
    }

    // Get the local Python server URL from environment variable or use default
    const pythonServerUrl = process.env.PYTHON_SERVER_URL || "http://localhost:5000";

    // Create a new FormData to send to the Python server
    const pythonFormData = new FormData();
    pythonFormData.append("file", file);
    pythonFormData.append("prompt", prompt || "<image>\n<|grounding|>Convert the document to markdown.");

    // Call the local Python server
    const pythonResponse = await fetch(`${pythonServerUrl}/ocr`, {
      method: "POST",
      body: pythonFormData,
    });

    if (!pythonResponse.ok) {
      const errorText = await pythonResponse.text();
      console.error("Python server error:", errorText);

      // Check if server is unavailable
      if (pythonResponse.status === 503 || pythonResponse.status === 500) {
        return NextResponse.json(
          { error: "OCR service is unavailable. Make sure the Python server is running on port 5000." },
          { status: 503 }
        );
      }

      return NextResponse.json(
        { error: `Python server error: ${errorText}` },
        { status: pythonResponse.status }
      );
    }

    const result = await pythonResponse.json();

    return NextResponse.json({ result: result.result || result.error || "No result returned" });
  } catch (error) {
    console.error("Error processing request:", error);

    // Check if it's a connection error to the Python server
    if (error instanceof TypeError && error.message.includes("fetch")) {
      return NextResponse.json(
        { error: "Cannot connect to Python server. Make sure it's running on http://localhost:5000" },
        { status: 503 }
      );
    }

    return NextResponse.json(
      { error: error instanceof Error ? error.message : "Unknown error occurred" },
      { status: 500 }
    );
  }
}
