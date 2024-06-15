var jsPsychWebgazerCalibrate = (function (jspsych) {
  'use strict';

  const info = {
      name: "webgazer-calibrate",
      parameters: {
          /** An array of calibration points, where each element is an array cointaining the coordinates for one calibration point: [x,y] */
          calibration_points: {
              type: jspsych.ParameterType.INT,
              default: [
                  [10, 10],
                  [10, 50],
                  [10, 90],
                  [50, 10],
                  [50, 50],
                  [50, 90],
                  [90, 10],
                  [90, 50],
                  [90, 90],
              ],
              array: true,
          },
          /** What should the subject do in response to the calibration point presentation? Options are 'click' and 'view'. */
          calibration_mode: {
              type: jspsych.ParameterType.SELECT,
              options: ["click", "view"],
              default: "click",
          },
          /** Size of the calibration points, in pixels */
          point_size: {
              type: jspsych.ParameterType.INT,
              default: 20,
          },
          /** Number of repetitions per calibration point */
          repetitions_per_point: {
              type: jspsych.ParameterType.INT,
              default: 1,
          },
          /** Whether or not to randomize the calibration point order */
          randomize_calibration_order: {
              type: jspsych.ParameterType.BOOL,
              default: false,
          },
          /** If calibration_mode is view, then this is the delay before calibration after the point is shown */
          time_to_saccade: {
              type: jspsych.ParameterType.INT,
              default: 1000,
          },
          /** If calibration_mode is view, then this is the length of time to show the point while calibrating */
          time_per_point: {
              type: jspsych.ParameterType.INT,
              default: 1000,
          },
      },
  };
  /**
   * **webgazer-calibrate**
   *
   * jsPsych plugin for calibrating webcam eye gaze location estimation.
   * Intended for use with the WebGazer eye-tracking extension, after the webcam has been initialized with the `webgazer-init-camera` plugin.
   *
   * @author Josh de Leeuw
   * @see {@link https://www.jspsych.org/plugins/jspsych-webgazer-calibrate/ webgazer-calibrate plugin} and
   * {@link https://www.jspsych.org/overview/eye-tracking/ eye-tracking overview} documentation on jspsych.org
   */
  class WebgazerCalibratePlugin {
      constructor(jsPsych) {
          this.jsPsych = jsPsych;
      }
      trial(display_element, trial) {
          var html = `
          <div id='webgazer-calibrate-container' style='position: relative; width:100vw; height:100vh'>
          </div>`;
          display_element.innerHTML = html;
          var wg_container = display_element.querySelector("#webgazer-calibrate-container");
          var reps_completed = 0;
          var points_completed = -1;
          var cal_points = null;
          const next_calibration_round = () => {
            CalibrationPoints = {}; // Reset CalibrationPoints array
              if (trial.randomize_calibration_order) {
                  cal_points = this.jsPsych.randomization.shuffle(trial.calibration_points);
              }
              else {
                  cal_points = trial.calibration_points;
              }
              points_completed = -1;
              next_calibration_point();
          };
          const calibrate = () => {
              this.jsPsych.extensions["webgazer"].resume();
              if (trial.calibration_mode == "click") {
                  this.jsPsych.extensions["webgazer"].startMouseCalibration();
              }
              next_calibration_round();
          };
          const next_calibration_point = () => {
            points_completed++;
            console.log('points_completed:', points_completed); // Log points_completed
        
            if (points_completed == cal_points.length) {
                reps_completed++;
                console.log('reps_completed:', reps_completed); // Log reps_completed
        
                if (reps_completed == trial.repetitions_per_point) {
                    console.log('Calibration done'); // Log when calibration is done
                    calibration_done();
                }
                else {
                    console.log('Next calibration round'); // Log when moving to the next round
                    next_calibration_round();
                }
            }
            else {
                var pt = cal_points[points_completed];
                console.log('Calibrating point:', pt); // Log the point being calibrated
                calibration_display_gaze_only(pt, points_completed);
            }
        };
          var CalibrationPoints = {}; // Define CalibrationPoints variable outside the function

         // Function definition
const calibration_display_gaze_only = (pt, index) => {
    console.log('calibration_display_gaze_only called with point:', pt, 'and index:', index); // Log when function is called
    var pt_id = "calibration-point-" + index; // create unique id
    var pt_html = `<div id="${pt_id}" style="width:${trial.point_size}px; height:${trial.point_size}px; border-radius:${trial.point_size}px; border: 2px solid #000; background-color: rgba(255, 0, 0, 1); position: absolute; left:${pt[0]}%; top:${pt[1]}%;"></div>`;
    wg_container.innerHTML = pt_html;
    setTimeout(function () {
        var pt_dom = document.getElementById(pt_id);
        if (pt_dom) {
            console.log('pt_dom found:', pt_dom); // Log when pt_dom is found
            // rest of the code
            if (trial.calibration_mode == "click") {
                pt_dom.style.cursor = "pointer";
                // Remove previous click event listener if exists
                pt_dom.removeEventListener("click", clickHandler);
                // Add click event listener
                pt_dom.addEventListener("click", () => clickHandler(pt_dom));
            }
            if (trial.calibration_mode == "view") {
                var br = pt_dom.getBoundingClientRect();
                var x = br.left + br.width / 2;
                var y = br.top + br.height / 2;
                var pt_start_cal = performance.now() + trial.time_to_saccade;
                var pt_finish = performance.now() + trial.time_to_saccade + trial.time_per_point;
                console.log('pt_start_cal:', pt_start_cal, 'pt_finish:', pt_finish); // Log pt_start_cal and pt_finish
                const watch_dot = () => {
                    if (performance.now() > pt_start_cal) {
                        console.log('calibrating point at:', x, y); // Log when calibrating point
                        this.jsPsych.extensions["webgazer"].calibratePoint(x, y, "click");
                    }
                    if (performance.now() < pt_finish) {
                        requestAnimationFrame(watch_dot);
                    } else {
                        console.log('Finished watching dot, moving to next calibration point'); // Log when moving to next calibration point
                        next_calibration_point();
                    }
                };
                console.log('Starting to watch dot'); // Log when starting to watch dot
                requestAnimationFrame(watch_dot);
            }
        }
    }, 0);
};


// Click event handler
const clickHandler = (pt_dom) => {
    const id = pt_dom.id;
    console.log('click event triggered for:', id); // Log when click event is triggered
    if (!CalibrationPoints[id]) { // initialises if not done
        CalibrationPoints[id] = 0;
    }
    CalibrationPoints[id]++; // increments values
    console.log('CalibrationPoints[' + id + '] incremented to:', CalibrationPoints[id]); // Log when CalibrationPoints[id] is incremented
    if (CalibrationPoints[id] == 5) { //only turn to yellow after 5 clicks
        //pt_dom.style.setProperty('background-color', 'yellow');
        pt_dom.setAttribute('disabled', 'disabled');
        console.log('CalibrationPoints[' + id + '] reached 5, moving to next calibration point'); // Log when moving to next calibration point
        pt_dom.removeEventListener("click", clickHandler); // remove the click event listener
        next_calibration_point();
    } else if (CalibrationPoints[id] < 5) {
        //Gradually increase the opacity of calibration points when click to give some indication to user.
        var opacity = (0.2 * CalibrationPoints[id]) + 0.2;
        pt_dom.style.setProperty('opacity', opacity);
    }
};

          
          const calibration_done = () => {
              if (trial.calibration_mode == "click") {
                  this.jsPsych.extensions["webgazer"].stopMouseCalibration();
              }
              wg_container.innerHTML = "";
              end_trial();
          };
          // function to end trial when it is time
          const end_trial = () => {
              this.jsPsych.extensions["webgazer"].pause();
              this.jsPsych.extensions["webgazer"].hidePredictions();
              this.jsPsych.extensions["webgazer"].hideVideo();
              // kill any remaining setTimeout handlers
              this.jsPsych.pluginAPI.clearAllTimeouts();
              // gather the data to store for the trial
              var trial_data = {};
              // clear the display
              display_element.innerHTML = "";
              // move on to the next trial
              this.jsPsych.finishTrial(trial_data);
          };
          calibrate();
      }
  }
  WebgazerCalibratePlugin.info = info;

  return WebgazerCalibratePlugin;

})(jsPsychModule);
