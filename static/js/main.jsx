//import { Button } from 'reactstrap';
//import React from 'react';
const Button = window.Reactstrap.Button;


const Collapse = window.Reactstrap.Collapse;
const Navbar = window.Reactstrap.Navbar;
const NavbarBrand = window.Reactstrap.NavbarBrand;
const Nav = window.Reactstrap.Nav;
const NavItem = window.Reactstrap.NavItem;
const NavLink = window.Reactstrap.NavLink;


const Router = window.ReactRouterDOM.BrowserRouter;
const Route = window.ReactRouterDOM.Route;
const ReactMarkdown = window.ReactMarkdown;

const Form = window.Reactstrap.Form;
const FormGroup = window.Reactstrap.FormGroup;
const Label = window.Reactstrap.Label;
const Input = window.Reactstrap.Input;


const UncontrolledDropdown = window.Reactstrap.UncontrolledDropdown;
const Dropdown = window.Reactstrap.Dropdown;
const DropdownToggle = window.Reactstrap.DropdownToggle;
const DropdownMenu = window.Reactstrap.DropdownMenu;
const DropdownItem = window.Reactstrap.DropdownItem;
const Spinner = window.Reactstrap.Spinner;



const axios = window.axios;

const Select = window.Select;


//import { Button } from 'reactstrap';

// Obtain the root 
const rootElement = document.getElementById('root');


class About extends React.Component {
    //

// Use the render function to return JSX component
    render() {
        return (

            <div>
                <h1>About</h1>
                <ReactMarkdown source={window.APP_CONFIG.about}/>
            </div>
        );
    }
}


// Create a ES6 class component
class MainPage extends React.Component {
    //

    constructor(props) {
        super(props);
        this.state = {
            file: null,
            predictions: [],
            imageSelected: false,
            url: null,
            isLoading: false,
            selectedOption: null,

        }
    }

    _onFileUpload = (event) => {
        this.setState({
            rawFile: event.target.files[0],
            file: URL.createObjectURL(event.target.files[0]),
            imageSelected: true
        })
    };

    _onUrlChange = (url) => {
        this.state.url = url;
        if ((url.length > 5) && (url.indexOf("http") === 0)) {
            this.setState({
                file: url,
                imageSelected: true
            })
        }
    };

    _clear = async (event) => {
        this.setState({
            file: null,
            imageSelected: false,
            predictions: [],
            rawFile: null,
            url: ""
        })
    };

    _predict = async (event) => {
        this.setState({isLoading: true});

        let resPromise = null;
        if (this.state.rawFile) {
            const data = new FormData();
            data.append('file', this.state.rawFile);
            resPromise = axios.post('/api/classify', data);
        } else {
            resPromise = axios.get('/api/classify', {
                params: {
                    url: this.state.file
                }
            });
        }

        try {
            const res = await resPromise;
            const payload = res.data;

            this.setState({predictions: payload.predictions, isLoading: false});
            console.log(payload)
        } catch (e) {
            alert(e)
        }
    };


    renderPrediction() {
        const predictions = this.state.predictions || [];

        if (predictions.length > 0) {

            const predictionItems = predictions.map((item, index) =>
                <li key={index}>{item.class} ({item.prob * 100}%) </li>
            );

            return (
                <div className="prediction-results">
                    <h3>Prediction Results</h3>
                    <ul>
                        {predictionItems}
                    </ul>
                </div>
            )

        } else {
            return null
        }
    }

    handleChange = (selectedOption) => {
        this.setState({selectedOption});
        console.log(`Option selected:`, selectedOption);
    };

    sampleUrlSelected  = (item) => {
        this._onUrlChange(item.url);
    };
    render() {
        const sampleImages = APP_CONFIG.sampleImages || [];
        return (
            <div className="container">
                <h2>{APP_CONFIG.description}</h2>
                <p className="text-center text-muted mb-4">Upload an image or provide a URL to identify the cattle breed</p>

                <Form>
                    <div className="row">
                        <div className="col-md-6">
                            <FormGroup>
                                <h4>📷 Upload Image</h4>
                                <div id={"upload_button"}>
                                    <Label for="imageUpload" className="btn btn-primary w-100">
                                        <Input type="file" name="file" id="imageUpload" accept="image/*" 
                                            onChange={this._onFileUpload}/>
                                        📁 Choose File
                                    </Label>
                                </div>
                            </FormGroup>
                        </div>
                        
                        <div className="col-md-6">
                            <FormGroup>
                                <h4>🔗 Image URL</h4>
                                <div className="mb-3">
                                    <UncontrolledDropdown>
                                        <DropdownToggle caret className="w-100">
                                            📋 Sample Images
                                        </DropdownToggle>
                                        <DropdownMenu>
                                            {sampleImages.map((si, index) =>
                                                <DropdownItem key={index} onClick={()=>this.sampleUrlSelected(si)}>
                                                    {si.name}
                                                </DropdownItem>)
                                            }
                                        </DropdownMenu>
                                    </UncontrolledDropdown>
                                </div>
                                <Input 
                                    value={this.state.url || ""} 
                                    name="url" 
                                    placeholder="Enter image URL..."
                                    onChange={(e)=>this._onUrlChange(e.target.value)}
                                />
                            </FormGroup>
                        </div>
                    </div>

                    {this.state.imageSelected && (
                        <div className="text-center">
                            <img src={this.state.file} className={"img-preview"} alt="Selected cattle"/>
                        </div>
                    )}

                    <div className="text-center mt-4">
                        <Button 
                            color="success" 
                            size="lg"
                            onClick={this._predict}
                            disabled={this.state.isLoading || !this.state.imageSelected}
                            className="me-3"
                        > 
                            🔍 Predict Breed
                        </Button>
                        <Button 
                            color="danger" 
                            size="lg"
                            onClick={this._clear}
                            disabled={this.state.isLoading}
                        > 
                            🗑️ Clear
                        </Button>
                    </div>

                    {this.state.isLoading && (
                        <div className="text-center mt-4">
                            <Spinner color="primary" type="grow" style={{width: '4rem', height: '4rem'}}/>
                            <p className="mt-3">Analyzing image...</p>
                        </div>
                    )}

                </Form>

                {this.renderPrediction()}
            </div>
        );
    }
}

class CustomNavBar extends React.Component {


    render() {
        const link = APP_CONFIG.code;
        return (
            <Navbar color="light" light fixed expand="md">
                <NavbarBrand href="/">{APP_CONFIG.title}</NavbarBrand>
                <Collapse navbar>
                    <Nav className="ml-auto" navbar>
                        <NavItem>
                            <NavLink href="/about">About</NavLink>
                        </NavItem>
                        <NavItem>
                            <NavLink href={link}>GitHub</NavLink>
                        </NavItem>

                    </Nav>
                </Collapse>
            </Navbar>
        )
    }
}

// Create a function to wrap up your component
function App() {
    return (


        <Router>
            <div className="App">
                <CustomNavBar/>
                <div>
                    <main role="main" className="container">
                        <Route exact path="/" component={MainPage}/>
                        <Route exact path="/about" component={About}/>

                    </main>


                </div>
            </div>
        </Router>
    )
}

(async () => {
    const response = await fetch('/config');
    const body = await response.json();

    window.APP_CONFIG = body;

    // Use the ReactDOM.render to show your component on the browser
    ReactDOM.render(
        <App/>,
        rootElement
    )
})();


