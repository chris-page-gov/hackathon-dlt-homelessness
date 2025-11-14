### 1. Inputs

* **Video file**: Path to the source MP4 on your local machine (presentations/assets/Hacking_Homelessness.mp4)
* **CSV file**: Each row should contain at least three columns: slide number, timestamp (in `HH:MM:SS` or `MM:SS` format), and speaker notes. Optional fields could include slide titles if you wish to override the notes on the slide itself.
* **Output path**: Destination for the generated PowerPoint.(presentations/assets)

### 2. Frame Extraction

* Use `ffmpeg` to extract a still image from the video at each specified timestamp.

  * **Use ffmpeg**: You can call `ffmpeg` from Python using `subprocess.run()` to extract a frame:

    ```bash
    ffmpeg -ss 00:00:16 -i input.mp4 -frames:v 1 -q:v 2 slide_2.png
    ```

    The `-ss` flag seeks to the timestamp and `-frames:v 1` captures a single frame.

### 3. PowerPoint Generation

* Use the `python-pptx` library to assemble the presentation. The steps are:

  1. Create a new presentation object.
  2. For each row in the CSV:

     * Add a new slide (choosing a layout that reserves space for an image and notes).
     * Insert the extracted image file onto the slide, sizing it appropriately.
     * Set the slide’s speaker notes to the text from the CSV.
     * If desired, set the slide title using the speaker notes or a separate column in your CSV.
  3. Save the finished `.pptx` to the specified output path.

### 4. Error Handling and Validation

* Validate that the timestamps in the CSV are in a recognised format and fall within the duration of the video. Give informative error messages if not.
* Check that the video file exists and is readable before processing.
* Ensure that all extracted images are cleaned up from temporary storage after the presentation is created.

### 5. Usage Example

1. Prepare a CSV file (`slides.csv`) like:

   ```
   slide,timestamp,notes
   1,00:00:00,All right, everyone, welcome. Over the next two days...
   2,00:00:16,This quote from Matt Downey at Crisis, it just hits home...
   ...
   ```
2. Run your script from the command line (or through a simple GUI) providing:

   * Path to `Hacking_Homelessness.mp4`
   * Path to `slides.csv`
   * Output path like `Hacking_Homelessness.pptx`

The resulting PowerPoint will have each extracted frame paired with its corresponding speaker notes.
