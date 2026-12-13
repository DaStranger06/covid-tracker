# Covid tracker

An Android app, written in Java in 2021, that shows Covid figures for one country at a time. It opens on Bangladesh; tap the country name to search for another.

- Total and daily cases, recoveries and deaths, plus active cases and tests
- A pie chart of the totals
- A searchable country list

The figures come from the public [disease.sh](https://disease.sh) API. Retrofit fetches them, Glide loads the images and EazeGraph draws the chart.

## Running it

Open the folder in Android Studio and run the `app` module. It targets Android 11 and needs Android 5.0 or later. The project uses 2021 build tools, so a current Android Studio will probably ask to upgrade them.
